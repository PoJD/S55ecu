"""Turn a map config from maps/ into an exact, reviewable set of BM3 changes.

Pure logic: no network, no account access. A tree is the slim form that
bm3_session returns: {"saveId", "tables": {id: {ext, name, units, min, max,
factor, rows, h, v}}}.
"""
import hashlib
import json
from pathlib import Path
import re
import tomllib

GEAR_LIMITS = ("KF_MDKMAX_GANG_MOD1", "KF_MDKMAX_GANG_MOD2")
# Pedal progression, moving and from standstill. 0 Comfort, 1 Sport, 2 Sport Plus. Shared.
PEDALS = ("KF_PEDAL_{}", "KF_PEDAL_{}_ANF")
PEDAL_TABLES = tuple(name.format(mode) for name in PEDALS for mode in range(3))
# Full scale of the sport display is the value times 8. The DME sends the scale as a code
# and knows only these steps (KL_EDA_P_BSSCAL2BUS). Torque has one table per unit setting.
POWER_SCALE = "K_EDA_P_ANZ_SPORT_BS_SCAL_CODE2"
TORQUE_SCALES = tuple(f"K_EDA_MD_ANZ_BS_SCAL_CODE{code}" for code in (0, 1, 4))
SCALE_STEPS = (10, 15, 20, 25, *range(30, 141, 10))
SLOT_COUNT = "MAPSWITCH_MODES"
ANTILAG = "ANTILAG_MAPACTIVATION"
# The tables every slot has of its own, CustomROM 1.2, read 2027-01-01 from the converted map.
SWITCHABLE = {
    "FKKVS", *(f"KFKE{c}" for c in range(6)), "KFRKRMX1N", "KFRKRMX2N", "KF_ATL_PVERD", "KF_DZWMIN_SPORT_SOT",
    "KF_FDZWT_PF1", "KF_FPLDMAX_NKW", "KF_FRKKORRF_1", "KF_LABAS_1", "KF_LABAS_2", "KF_LAMIN_H", *GEAR_LIMITS,
    "KF_RFMAXATL_KR", "KF_ZWMIN_WSOT", "KF_ZW_PF1", "KL_RF_MAX", "KL_RF_MAX_UESP", "KL_TD_SOUND_MX_SPORT",
    POWER_SCALE, "K_NKW_SOUND_MX", "K_PLD_SOLL_MAX"}
UNIT_NAMES = {"Upm": "RPM", "Grad C": "Deg C"}  # Converted maps use German units and lose the degree sign.
EDITED = (*GEAR_LIMITS, *PEDAL_TABLES, *TORQUE_SCALES, POWER_SCALE)
META = ("ext", "name", "units", "min", "max", "factor")
# 550 Nm is BMW's own peak for this car and for the M2 CS, so the torque monitoring
# tables stay stock. 350 kW is the project's limit. BMW rates the M2 CS at 331 kW.
MAX_NM = 550
MAX_KW = 350
KW_TOLERANCE = 0.5  # The tables are linear between points, so power bulges there. Also rounding.
# What a config may ask BM3 to switch off. That depends on one car's hardware and its owner, so
# nothing goes off unless his config names it.
SWITCHES = {"catalyst monitor": "dpCelOff", "OPF monitor": "opfOff", "speed limiter": "vmaxOff"}
# BM3's Torque By Gear. The app has no slider above 6th, so a DCT's 7th only follows its curve.
# BM3's own burble settings, as its CUSTOM type takes them: the two keys or one value, and the web app's slider range.
# BM3 applies them on top of the tables when the map is downloaded. On the S55 they cover Sport and Sport Plus only.
BURBLE = {"speed_kmh": (("burbleMinSpeed", "burbleMaxSpeed"), 0, 200, 1), "rpm": (("burbleMinRPM", "burbleMaxRPM"), 1100, 8000, 50),
          "seconds": (("burbleDur", "burbleDurSport"), 0.1, 5, 0.1), "aggression": (("burbleAggNorm", "burbleAgg"), 0, 12, 0.1)}
GEAR_KEYS = dict(enumerate(("1st", "2nd", "3rd", "4th", "5th", "6th"), 1))
CARS = Path(__file__).resolve().parent.parent / "cars"
# Gears and the table with the gearbox's limit, by what BM3 calls the gearbox, letter for letter. Only "Manual" was
# seen in an account. "DCT" leaves no doubt if BM3 says it. Any other word is added here on evidence, never guessed.
GEARBOXES = {"Manual": (6, "KL_MDKMX_ATL_HS"), "DCT": (7, "KL_MDKMX_ATL_DKG")}
UNKNOWN_GEARBOX = GEARBOXES["DCT"]  # A guess for looking at files offline. check_gearbox keeps it from every write.
RPM_LIMIT = "KWBNMXALU"
IDENTITY = ("engine_type", "transmission", "chassis")
CAR_FIELDS = {"name": str, "status": str, "evidence": str, "engine_type": str, "transmission": str, "chassis": str,
              "stock_rom": str, "converted_rom": str, "gears": int, "engine_limit": str, "stock_nm": int, "red_line": int,
              "bmw_nm": int, "bmw_nm_rpm": list, "bmw_kw": int, "bmw_kw_rpm": list,
              "conversion_axes": list, "conversion_missing": list, "conversion_resampled": list}


class PlanError(ValueError):
    """The config or the map does not allow a safe plan."""


def need(condition, message):
    if not condition:
        raise PlanError(message)


def number(value):
    return type(value) in (int, float)


def load_toml(text):
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise PlanError(f"Invalid TOML: {error}") from error


def load_car(name, folder=CARS):
    """A car's profile from cars/: which stock map it has, and which tables hold its limits."""
    need(isinstance(name, str) and re.fullmatch(r"[a-z0-9-]{3,40}", name), "car is the name of a file in cars/.")
    path = folder / f"{name}.toml"
    need(path.is_file(), f"There is no cars/{name}.toml. See docs/another-car.md.")
    car = load_toml(path.read_text(encoding="utf-8"))
    need(set(car) == set(CAR_FIELDS) and all(type(car[k]) is kind for k, kind in CAR_FIELDS.items()),
         f"cars/{name}.toml: expected exactly " + ", ".join(CAR_FIELDS) + ".")
    need(car["status"] in ("candidate", "readback", "driven"), "A car's status is candidate, readback or driven.")
    need(all(car[k] for k in ("engine_type", "transmission", "chassis", "stock_rom")), "A car's profile has an empty field.")
    need(car["status"] == "candidate" or (car["name"] and car["evidence"]), "A confirmed car needs a name and evidence.")
    need(all(len(car[k]) == 2 and all(type(v) is int for v in car[k]) for k in ("bmw_nm_rpm", "bmw_kw_rpm"))
         and (car["status"] == "candidate" or (300 <= car["bmw_nm"] <= 700 and 200 <= car["bmw_kw"] <= 400)),
         "bmw_nm and bmw_kw are BMW's published figures, each with the two engine speeds of its range.")
    need(car["gears"] in (6, 7) and 6000 <= car["red_line"] <= 8000, "A car has 6 or 7 gears and a red line of 6,000 to 8,000 rpm.")
    need(car["status"] == "candidate" or (car["converted_rom"] and car["transmission"] in GEARBOXES),
         "A confirmed car needs converted_rom, and its gearbox in the list in tools/bm3_plan.py.")
    gears, limit = GEARBOXES.get(car["transmission"], UNKNOWN_GEARBOX)
    need((car["gears"], car["engine_limit"]) == (gears, limit),
         f"A car whose gearbox BM3 calls {car['transmission']} has {gears} gears and its limit in {limit}.")
    return car


def identity(stock):
    """What BM3 says about a stock map, without anything that names one single car."""
    chassis = re.search(r"-([A-Z]\d{3})-", stock.get("fullVehicleString") or "")
    return {"engine_type": stock.get("engineType") or "", "transmission": stock.get("transmission") or "",
            "chassis": chassis[1] if chassis else "", "stock_rom": stock.get("romVersion") or ""}


def check_car(car, found):
    wrong = [f"{key} is {found.get(key) or 'unknown'}, not {car[key]}" for key in (*IDENTITY, "stock_rom") if found.get(key) != car[key]]
    need(not wrong, f"This is not the car of the config, {car['name']}: " + "; ".join(wrong) + ". See docs/another-car.md.")


def check_copy(car, copy, converted=True):
    """The converted map must be of the same car. Its ROM has another name than the stock map's, and a known one."""
    found = {key: copy.get(key) for key in IDENTITY} if "stock_rom" in copy else identity(copy)
    rom = copy.get("stock_rom") or copy.get("romVersion")
    wrong = [f"{key} is {found.get(key) or 'unknown'}, not {car[key]}" for key in IDENTITY if found.get(key) != car[key]]
    if converted and (rom or "unknown") != (car["converted_rom"] or "not in the car's profile"):
        wrong.append(f"its ROM is {rom or 'unknown'}, expected {car['converted_rom'] or 'none yet, converted_rom is empty'}")
    need(not wrong, "The CustomROM copy does not belong to this car's profile: " + "; ".join(wrong) + ". See docs/another-car.md.")


def check_roms(car, tree, stock):
    """What was opened must be what the map list named."""
    for what, side, rom in (("stock map", stock, car["stock_rom"]), ("copy", tree, car["converted_rom"])):
        check_tree(car, what, side, rom)


def check_tree(car, what, tree, rom):
    """One opened map: the ROM it should be of, and the engine speed up to which the profile lets power be checked."""
    need(rom and tree.get("romVersion") == rom, f"The {what}'s tables are of ROM {tree.get('romVersion') or 'unknown'}, not {rom or 'in the profile'}.")
    limit = max(x for row in find(tree["tables"], RPM_LIMIT)["rows"] for x in row)
    need(limit == car["red_line"], f"The {what}'s rpm limit is {limit:.0f}, not the {car['red_line']} of this car's profile.")


def check_gearbox(car):
    """Before any write. Offline an unknown gearbox may be looked at, as a guess."""
    need(car["transmission"] in GEARBOXES, f"BM3 calls this gearbox \"{car['transmission']}\", and nobody has established which limit table "
         "it uses. Nothing can be written for it. See docs/another-car.md.")


def load_config(text, cars=CARS):
    config = load_toml(text)
    required = {"name", "car", "status", "base", "slot"}
    need(required <= set(config) <= required | {"pedal", "display", "burble", "switched_off", "version", "description"},
         "Expected name, car, status, base, slot and optionally pedal, display, burble, switched_off, version and description.")
    config["car"] = load_car(config["car"], cars)
    off = config.get("switched_off", [])
    need(isinstance(off, list) and all(isinstance(v, str) and v in SWITCHES for v in off), "switched_off takes " + ", ".join(SWITCHES) + ".")
    need(("version" in config) == ("description" in config), "version and description go together.")
    need(re.fullmatch(r"\d+\.\d+", str(config.get("version", "1.0"))) and isinstance(config.get("version", ""), str)
         and isinstance(config.get("description", ""), str), 'version is text like "1.0", and description is text.')
    need(config.get("pedal", "sport") == "sport", "pedal is sport or absent.")
    need(isinstance(config["name"], str) and re.fullmatch(r"[\w .-]{3,60}", config["name"]),
         "Expected a short map name.")
    need(config["status"] in ("draft", "approved"), "Status is draft or approved.")
    need(config["base"] == "stock", "Only the stock map is supported as a base.")
    display = config.get("display", {"power_ps": 480, "torque_nm": 640})
    need(isinstance(display, dict) and set(display) == {"power_ps", "torque_nm"}
         and all(type(v) is int and v / 8 in SCALE_STEPS for v in display.values()),
         "display takes power_ps and torque_nm, as scales the car knows, such as 480 or 560.")
    if "burble" in config:
        burble_settings(config["burble"])
    slots = config["slot"]
    need(isinstance(slots, list) and 1 <= len(slots) <= 4, "Expected one to four slots.")
    for index, slot in enumerate(slots, 1):
        need(isinstance(slot, dict) and {"role"} <= set(slot) <= {"role", "torque", "reduction_pct"},
             f"Slot {index}: unexpected fields.")
        need(isinstance(slot["role"], str) and slot["role"], f"Slot {index}: missing role.")
        if "torque" in slot:
            check_torque(index, slot["torque"], config["car"]["gears"])
        cuts = slot.get("reduction_pct", {})
        need(isinstance(cuts, dict) and set(cuts) <= {f"gear{g}" for g in GEAR_KEYS}
             and all(type(v) is int and v in range(0, 90, 5) for v in cuts.values()),
             f"Slot {index}: reductions are 0 to 85 % in steps of 5 for gear1 to gear6.")
    return config


def burble_settings(burble):
    """The config's burble section as BM3's settings, the same for Sport and Sport Plus."""
    need(isinstance(burble, dict) and set(burble) == set(BURBLE), "burble takes " + ", ".join(BURBLE) + ".")
    settings = {"burbleType": "CUSTOM"}
    for name, (keys, low, high, step) in BURBLE.items():
        ranged = name in ("speed_kmh", "rpm")
        values = burble[name] if ranged else [burble[name]] * 2
        need(isinstance(values, list) and len(values) == 2
             and all(type(v) in (int, float) and low <= v <= high and abs(v / step - round(v / step)) < 1e-6 for v in values)
             and (not ranged or values[0] < values[1]),
             f"burble: {name} is {'[lowest, highest]' if ranged else 'one number'} from {low} to {high} in steps of {step}.")
        settings.update(zip(keys, (int(v) if v == int(v) else v for v in values)))
    return settings


def check_torque(index, curve, gears):
    name, shares = f"Slot {index}", {f"gear{g}" for g in range(1, gears + 1)}
    need(isinstance(curve, dict) and {"rpm", "nm"} <= set(curve) <= {"rpm", "nm"} | shares,
         f"{name}: torque takes rpm, nm and gear1 to gear{gears}.")
    rpm, values = curve["rpm"], curve["nm"]
    need(isinstance(rpm, list) and len(rpm) >= 2 and all(map(number, rpm))
         and all(a < b for a, b in zip(rpm, rpm[1:])), f"{name}: rpm must increase.")
    need(isinstance(values, list) and len(values) == len(rpm)
         and all(number(v) and 0 < v <= MAX_NM for v in values),
         f"{name}: expected one nm value per rpm point, up to {MAX_NM}.")
    need(all(number(curve[g]) and 0.3 <= curve[g] <= 1 for g in shares & set(curve)),
         f"{name}: a gear's share of the curve is 0.3 to 1.")


def interpolate(xs, ys, x):
    """Linear between points, held at the ends."""
    if x <= xs[0]:
        return ys[0]
    for a, b, c, d in zip(xs, xs[1:], ys, ys[1:]):
        if x <= b:
            return c + (d - c) * (x - a) / (b - a)
    return ys[-1]


def value_at(table, x, y):
    column = [interpolate(table["h"], row, x) if len(row) > 1 else row[0] for row in table["rows"]]
    return interpolate(table["v"], column, y) if len(column) > 1 else column[0]


def quantize(table, value):
    """Store what the table can hold, and refuse what it cannot."""
    need(table["min"] <= value <= table["max"], f"{table['name']}: {value} is out of range.")
    step = table["factor"]
    return round(round((value - table["min"]) / step) * step + table["min"], 6) if step else value


def same(table, left, right):
    return len(left) == len(right) and all(
        len(a) == len(b) and all(abs(p - q) <= table["factor"] * 0.51 + 1e-9 for p, q in zip(a, b))
        for a, b in zip(left, right))


def stored_limit(table, value, before=0):
    """A torque limit as the table will hold it. Rounding may not lift it over 550 Nm or over stock."""
    value = quantize(table, value)
    need(value <= max(MAX_NM, before) + 1e-6, f"{table['name']}: rounding gives {value:.1f} Nm, above the project's limit.")
    return value


def scale(table):
    """What a cell's number means."""
    unit = re.sub(r"[^ -~]", "", table["units"]).strip()
    return [UNIT_NAMES.get(unit, unit), table["min"], table["max"], table["factor"]]


def find(tables, name):
    need(name in tables, f"Table {name} is missing from this map.")
    return tables[name]


def slot_copy(tables, slot):
    """Slot 1's values on slot n's own axes, for every switchable table.

    A converted map's slots 2 to 4 hold CustomROM presets, not slot 1's values.
    """
    suffix = f"_MAP{slot}"
    result = {}
    for name, target in tables.items():
        if name.endswith(suffix):
            base = find(tables, name.removesuffix(suffix))
            xs = target["h"] if len(target["rows"][0]) > 1 else [0]
            ys = target["v"] if len(target["rows"]) > 1 else [0]
            result[name] = base["rows"] if (base["h"], base["v"]) == (target["h"], target["v"]) else [
                [quantize(target, value_at(base, x, y)) for x in xs] for y in ys]
    need(result, f"Slot {slot} has no switchable tables. Is this a CustomROM map?")
    return result


def torque(curve, gear, rpm):
    value = interpolate(curve["rpm"], curve["nm"], rpm) * curve.get(f"gear{gear}", 1)
    need(value <= MAX_NM and value * rpm / 9549.3 <= MAX_KW + KW_TOLERANCE,
         f"Gear {gear} at {rpm:.0f} rpm: {value:.0f} Nm is above the project's limit.")
    return value


def peak_power(xs, ys):
    """Highest kW of a torque line, also between its points: T = a + b n peaks at -a / 2b."""
    best = (0, 0)
    for (x, t), (x2, t2) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        slope = (t2 - t) / (x2 - x)
        top = -(t - slope * x) / (2 * slope) if slope < 0 else x2
        for n in (x, x2, *([top] if x < top < x2 else [])):
            best = max(best, ((t + slope * (n - x)) * n / 9549.3, n))
    return best


def check_ceiling(tables, slots, car):
    """The rows as they will be stored, in every gear and slot, between the points as well."""
    engine, red_line = tables[car["engine_limit"]], car["red_line"]
    for slot in range(1, slots + 1):
        for gear in range(1, car["gears"] + 1):
            lines = [(engine["h"], engine["rows"][0])]
            for name in GEAR_LIMITS:
                table = tables[name + ("" if slot == 1 else f"_MAP{slot}")]
                lines.append((table["h"], table["rows"][table["v"].index(gear)]))
            points = sorted({1000, red_line, *(x for xs, _ in lines for x in xs if 1000 < x < red_line)})
            for a, b in zip(points, points[1:]):
                ends = [[interpolate(xs, ys, x) for x in (a, b)] for xs, ys in lines]
                cuts = sorted({a, b, *(a + (b - a) * (p[0] - q[0]) / (p[0] - q[0] - p[1] + q[1]) for p in ends for q in ends
                                       if (p[0] - q[0]) * (p[1] - q[1]) < 0)})
                low = [min(interpolate((a, b), p, x) for p in ends) for x in cuts]
                power, rpm = peak_power(cuts, low)
                need(max(low) <= MAX_NM + 1e-6 and power <= MAX_KW + KW_TOLERANCE,
                     f"Slot {slot}, gear {gear}: {max(low):.1f} Nm and {power:.1f} kW near {rpm:.0f} rpm "
                     "are above the project's limit.")


def gear_rows(table, rows, curve, gears):
    """Write the car's gears. Neutral and unused rows keep their values."""
    rows = [list(row) for row in rows]
    for gear in range(1, gears + 1):
        need(gear in table["v"], f"{table['name']}: gear {gear} is not on the axis.")
        rows[table["v"].index(gear)] = [stored_limit(table, torque(curve, gear, rpm)) for rpm in table["h"]]
    return rows


def engine_rows(config, stock):
    """Open the gearbox's shared limit only as far as the slots' own curves need."""
    limit, gears = find(stock["tables"], config["car"]["engine_limit"]), range(1, config["car"]["gears"] + 1)
    curves = [slot["torque"] for slot in config["slot"] if "torque" in slot]
    return [[stored_limit(limit, max([old, *(torque(c, g, rpm) for c in curves for g in gears)]), old)
             for rpm, old in zip(limit["h"], limit["rows"][0])]]


def pedal_rows(config, stock):
    """Stock pedal curves, or Sport's curve in every drive mode, on each mode's own axis."""
    tables = {name: find(stock["tables"], name) for name in PEDAL_TABLES}
    wanted = {name: table["rows"] for name, table in tables.items()}
    for name in PEDALS if config.get("pedal") else ():
        sport = tables[name.format(1)]
        for other in (name.format(0), name.format(2)):
            wanted[other] = [[quantize(tables[other], value_at(sport, x, y)) for x in tables[other]["h"]]
                             for y in tables[other]["v"]]
    return wanted


def rising(axis):
    return all(a < b for a, b in zip(axis, axis[1:]))


def check_base(tree, stock, car):
    """Refuse a map that is not a complete conversion of stock with stock's shared tables."""
    check_roms(car, tree, stock)
    tables, drift, edited = tree["tables"], [], (*EDITED, car["engine_limit"])
    limit = max(find(stock["tables"], car["engine_limit"])["rows"][0])
    need(abs(limit - car["stock_nm"]) <= 1, f"The stock map permits {limit:.0f} Nm, not the {car['stock_nm']} Nm of this car's profile.")
    missing = stock["tables"].keys() - tables.keys() - set(car["conversion_missing"])
    need(not missing, "Not a clean copy of stock. Missing: " + ", ".join(sorted(missing)[:8]))
    for name, old in stock["tables"].items():
        if name in tables:
            new = tables[name]
            if scale(old) != scale(new) \
                    or ((old["h"], old["v"]) != (new["h"], new["v"]) and name not in car["conversion_axes"]) \
                    or (name not in edited and not same(old, old["rows"], new["rows"])):
                drift.append(name)
    need(not drift, "Not a clean copy of stock. These tables differ: " + ", ".join(sorted(drift)[:8]))
    switchable = SWITCHABLE | {name[:-5] for name in tables if re.search(r"_MAP[234]$", name)}
    missing = [f"{name}_MAP{slot}" for name in switchable for slot in (2, 3, 4) if f"{name}_MAP{slot}" not in tables]
    need(not missing, "A slot is incomplete. Missing: " + ", ".join(sorted(missing)[:8]))
    drift = [f"{name}_MAP{slot}" for name in switchable for slot in (2, 3, 4)
             if scale(tables[f"{name}_MAP{slot}"]) != scale(find(tables, name))]
    need(not drift, "A slot's table has another scale: " + ", ".join(sorted(drift)[:8]))
    uneven = [name for name in tables for base in [re.sub(r"_MAP[234]$", "", name)]
              if (base in switchable or base in edited) and not (rising(tables[name]["h"]) and rising(tables[name]["v"]))]
    need(not uneven, "An axis does not rise: " + ", ".join(sorted(uneven)[:8]))


def resampled(tables, stock):
    """Where a slot's own axes cannot hold slot 1's stock surface. Worst difference of each table."""
    found = []
    for name, table in tables.items():
        base = stock["tables"].get(re.sub(r"_MAP[234]$", "", name))
        if base is None or base is table or name in stock["tables"] or name.startswith((*GEAR_LIMITS, POWER_SCALE)):
            continue
        grids = []
        for axis in ("h", "v"):
            points = sorted({*base[axis], *table[axis]})
            grids.append(sorted({*points, *((a + b) / 2 for a, b in zip(points, points[1:]))}))
        gap, x, y = max(((value_at(table, x, y) - value_at(base, x, y), x, y) for x in grids[0] for y in grids[1]),
                        key=lambda g: abs(g[0]))
        if abs(gap) > table["factor"] * 0.51 + 1e-9:
            found.append((name, f"{name} ({table['name']}): {gap:+.3g} {table['units']} at {x:g} / {y:g}"))
    return found


def check_resampled(config, tables, stock):
    """The known differences as text. An unknown one stops the plan: it may concern ignition or protection."""
    found = [(name, words) for name, words in resampled(tables, stock)
             if not re.search(r"_MAP[234]$", name) or int(name[-1]) <= len(config["slot"])]
    new = [words for name, words in found if re.sub(r"_MAP[234]$", "", name) not in config["car"]["conversion_resampled"]]
    need(not new, "Slots cannot hold these stock values on their own axes, and the car's profile does not know it: " + "; ".join(new[:4]))
    return [words for _, words in found]


def target_tables(config, tree, stock):
    """Every table value the config demands, whether or not it differs today."""
    car = config["car"]
    check_base(tree, stock, car)
    tables, slots = tree["tables"], config["slot"]
    wanted = {SLOT_COUNT: [[len(slots)]], ANTILAG: [[0] * len(find(tables, ANTILAG)["rows"][0])],
              **{name: find(stock["tables"], name)["rows"] for name in GEAR_LIMITS},
              car["engine_limit"]: engine_rows(config, stock), **pedal_rows(config, stock)}
    for index in range(2, len(slots) + 1):
        wanted.update(slot_copy({**tables, **stock["tables"]}, index))
    for index, slot in enumerate(slots, 1):
        if "torque" in slot:
            for name in GEAR_LIMITS:
                name += "" if index == 1 else f"_MAP{index}"
                wanted[name] = gear_rows(tables[name], wanted[name], slot["torque"], car["gears"])
    if display := config.get("display"):
        wanted.update({name: [[display["torque_nm"] / 8]] for name in TORQUE_SCALES})
        for index in range(1, len(slots) + 1):
            wanted[POWER_SCALE + ("" if index == 1 else f"_MAP{index}")] = [[display["power_ps"] / 8]]
    check_ceiling({name: {**table, "rows": wanted.get(name, table["rows"])} for name, table in tables.items()}, len(slots), car)
    return wanted


def slot_settings(settings, index):
    if index == 1:
        return settings.get("mapConfig") or {}
    others = settings.get("multiMapConfigs") or []
    need(len(others) >= index - 1, f"Slot {index} has no configuration entry.")
    return others[index - 2] or {}


def plain(value):
    """BM3 stores switches as true, "true" or nothing. Compare what they mean."""
    text = str(value).lower()
    return "0" if text in ("none", "false", "") else text


def target_settings(config, settings):
    """Torque By Gear and burbles per slot, and AntiLag off. Other settings stay as they are."""
    changes, burble = {}, burble_settings(config["burble"]) if "burble" in config else {}
    for index, slot in enumerate(config["slot"], 1):
        current, cuts = slot_settings(settings, index), slot.get("reduction_pct", {})
        wanted = {f"boostRedux{key}": cuts.get(f"gear{gear}", 0) for gear, key in GEAR_KEYS.items()}
        wanted["boostReduxEnabled"] = any(wanted.values())
        wanted.update(burble)
        changed = {k: v for k, v in wanted.items() if plain(current.get(k)) != plain(v)}
        if index == 1:
            changed.update({k: True for k in map(SWITCHES.get, config.get("switched_off", ())) if plain(current.get(k)) != "true"})
        if display := config.get("display"):
            scales = {"sportDisplayPowerHpPsMax": display["power_ps"]}
            if index == 1:
                scales["sportDisplayTorqueNmMax"] = display["torque_nm"]
            changed.update({k: v for k, v in scales.items() if plain(current.get(k)) != plain(v)})
        # Unset is not off here: conversion enables AntiLag with default settings.
        if index == 1 and str(current.get("antiLagCustom")).lower() != "false":
            changed["antiLagCustom"] = "false"
        if changed:
            changes[str(index)] = changed
    return changes


def canonical(value):
    """550 and 550.0 are one value, whichever program wrote the JSON."""
    if isinstance(value, dict):
        return {key: canonical(v) for key, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [canonical(v) for v in value]
    return float(value) if number(value) else value


def digest(value):
    return hashlib.sha256(json.dumps(canonical(value), sort_keys=True).encode()).hexdigest()[:12]


def with_id(plan):
    return {**plan, "plan_id": digest(plan)}


def find_map(maps, name, own_profile=None):
    """The config's own map, or None. Refuses anything a tuner or BM3 made.

    BM3 stamps a saved map with the saver's tuner profile, so the owner's own is accepted.
    """
    found = [m for m in maps if m["name"] == name]
    need(len(found) <= 1, "More than one map has this name.")
    if not found:
        return None
    return check_own(found[0], own_profile)


def check_own(target, own_profile=None):
    need(target.get("customRom") and not target.get("stock"), "The named map is not a CustomROM copy.")
    need(not (target.get("mapRequestId") or target.get("tunerId") not in (None, "", own_profile) or target.get("exportBlocked")
              or target.get("locked")), "The named map belongs to a tuner or is protected.")
    return target


def find_stock(maps):
    found = [m for m in maps if m.get("stock") and not m.get("customRom")]
    need(len(found) == 1, "Expected exactly one stock map.")
    return found[0]


def one_car(maps):
    """The account's only car. Every plan is for it."""
    cars = {m["vin"] for m in maps if m.get("vin")}
    need(len(cars) == 1, "Expected exactly one car in the account.")
    return cars.pop()


def plan_create(config, maps, note):
    stock, car = find_stock(maps), one_car(maps)
    need(stock.get("vin") == car, "The stock map does not belong to the account's car.")
    return with_id({"action": "create", "config": config["name"], "car": car, "map": stock["id"], "identity": identity(stock),
                    "revision": stock.get("saveId"), "maps": sorted(m["id"] for m in maps), "writes": [
                        ["/map/crom", {"id": stock["id"]}],
                        ["/map/rename", {"id": None, "name": config["name"], "desc": note["desc"],
                                         "version": note["version"]}]]})


def changelog_note(text, name):
    """The map's section of CHANGELOG.md: BM3's map description, version and version comment."""
    sections = re.split(r"^## +(.+?) *$", text, flags=re.M)
    found = [body.strip() for title, body in zip(sections[1::2], sections[2::2]) if title == name]
    need(len(found) == 1, f'CHANGELOG.md needs exactly one section "{name}".')
    entries = re.split(r"^### +", found[0], flags=re.M)[1:]
    need(entries, f'The section "{name}" has no version entry.')
    version = re.match(r"(\d+\.\d+), \d{4}-\d\d-\d\d *\n", entries[0])
    need(version, 'A version entry starts with "### 1.0, 2027-01-02".')
    return {"desc": re.sub(r"^### +", "", found[0], flags=re.M), "version": version[1],
            "comment": " ".join(entries[0].split())}


def map_note(config, changelog):
    """From the config itself, or from CHANGELOG.md."""
    if "version" not in config:
        return changelog_note(changelog, config["name"])
    text = config["description"].strip()
    return {"desc": text, "version": config["version"], "comment": " ".join(f"{config['version']} {text}".split())}


def note_differs(note, target):
    """BM3 may change line ends and outer blanks. The words must be equal."""
    return (note["desc"].split(), note["version"]) != ((target.get("desc") or "").split(), target.get("version"))


def plan_change(config, target, tree, stock, settings, note):
    tables, changes = tree["tables"], {}
    need(target.get("vin"), "BM3 does not say which car this map is for.")
    check_copy(config["car"], target)
    need(target.get("romVersion") == tree.get("romVersion"), "The map list and the opened map name different ROMs.")
    for name, rows in sorted(target_tables(config, tree, stock).items()):
        if not same(tables[name], rows, tables[name]["rows"]):
            changes[name] = rows
    deviations = check_resampled(config, {k: {**t, "rows": changes.get(k, t["rows"])} for k, t in tables.items()}, stock)
    described = note if changes or note_differs(note, target) else None
    changed = target_settings(config, settings)
    # The ID covers the car, this very map and revision, all content before, and each request.
    return with_id({"action": "change", "config": config["name"], "car": target["vin"], "map": target["id"],
                    "identity": identity(target), "deviations": deviations,
                    "replaces": {k: target.get(k) for k in ("desc", "version")} if described and note_differs(note, target) else None,
                    "revision": tree["saveId"], "rom": tree["romVersion"], "tables": changes, "settings": changed,
                    "start": digest([tables, tree.get("related"), settings]), "note": described,
                    "writes": change_writes(target, tables, changes, settings, changed, described)})


def change_writes(target, tables, changes, settings, changed, note):
    """The exact requests of a change, in order, as the web app sends them."""
    writes = []
    if changes:
        data = {tables[name]["ext"]: {
            "def": {"extId": tables[name]["ext"]}, "rows": [{"values": row} for row in rows],
            "vAxis": {"values": tables[name]["v"]}, "hAxis": {"values": tables[name]["h"]}}
            for name, rows in changes.items()}
        writes.append(["/map/v2/saveall", {
            "mapName": target["name"], "mapDesc": note["desc"], "mapVersion": note["version"],
            "mapId": target["id"], "newMap": False, "newVersion": True,
            "versionComments": note["comment"], "tableTree": {"tableData": data}}])
    writes += [["/map/saveconfig", {"id": target["id"], "activeSlot": int(index),
                                    "mapConfig": {**slot_settings(settings, int(index)), **values}}]
               for index, values in changed.items()]
    if note and not changes:
        writes.append(["/map/rename", {"id": target["id"], "name": target["name"], "desc": note["desc"],
                                       "version": note["version"]}])
    return writes


def verify(before, after, plan):
    """Compare a fresh readback with the plan, including all tables left alone."""
    problems = []
    if before["tables"].keys() != after["tables"].keys():
        return ["The set of tables changed."]
    if before["romVersion"] != after["romVersion"]:
        problems.append("the ROM version changed")
    old, new = (side.get("related") or {} for side in (before, after))
    problems += [f"{name}: a table outside the editable ones changed" for name in sorted(old.keys() | new.keys())
                 if old.get(name) != new.get(name)]
    for name, old in before["tables"].items():
        new = after["tables"][name]
        if (old["h"], old["v"]) != (new["h"], new["v"]):
            problems.append(f"{name}: an axis changed")
        if [old[k] for k in META] != [new[k] for k in META]:
            problems.append(f"{name}: its definition changed")
        if not same(old, plan["tables"].get(name, old["rows"]), new["rows"]):
            problems.append(f"{name}: " + ("does not match the plan" if name in plan["tables"]
                                           else "changed without being planned"))
    return problems


def compare(left, right):
    """Two pulled maps, as counts and names only. Covers what BM3 lists but lets nobody edit."""
    lines = []
    for kind, differs in (("tables", lambda a, b: [scale(a), a["h"], a["v"]] != [scale(b), b["h"], b["v"]]
                                                  or not same(a, a["rows"], b["rows"])),
                          ("related", lambda a, b: a != b)):
        a, b = (side.get(kind) or {} for side in (left, right))
        both = sorted(a.keys() & b.keys())
        different = [name for name in both if differs(a[name], b[name])]
        lines.append(f"{'Editable' if kind == 'tables' else 'Other'} tables: {len(both)} compared, {len(different)} differ, "
                     f"{len(a.keys() - b.keys())} only in the first, {len(b.keys() - a.keys())} only in the second")
        lines += [f"  differs: {name}" for name in different]
    return [f"ROM {left['romVersion']} and {right['romVersion']}", *lines]


def verify_settings(before, after, plan):
    """BM3 stamps each save and fills slots 2 to 4 from slot 1. Anything else is a problem."""
    count = 1 + len(before.get("multiMapConfigs") or [])
    if count != 1 + len(after.get("multiMapConfigs") or []):
        return ["the number of slot settings changed"]
    problems = []
    for index in range(1, count + 1):
        expected = {**slot_settings(before, index), **plan["settings"].get(str(index), {})}
        actual = slot_settings(after, index)
        first = slot_settings(after, 1)
        filled = {key for key in actual.keys() - expected.keys()
                  if index > 1 and key in first and plain(actual[key]) == plain(first[key])}
        problems += [f"slot {index}: setting {key}" for key in sorted(expected.keys() | actual.keys())
                     if key not in filled | {"changedBy", "changedDate"}
                     and str(expected.get(key)).lower() != str(actual.get(key)).lower()]
    return problems


def draft_car(found, stock, copy=None):
    """A profile to start from, out of a pulled stock map and its conversion. Names only, no table values."""
    tables = stock["tables"]
    count, engine = GEARBOXES.get(found["transmission"], UNKNOWN_GEARBOX)
    gears = max(find(tables, GEAR_LIMITS[0])["v"])
    top = max(find(tables, engine)["rows"][0])
    axes = missing = moved = ()
    if copy:
        filled = {**copy["tables"], **{k: {**copy["tables"][k], "rows": rows} for slot in (2, 3, 4)
                                       for k, rows in slot_copy({**copy["tables"], **tables}, slot).items()}}
        moved = sorted({re.sub(r"_MAP[234]$", "", name) for name, _ in resampled(filled, stock)})
        missing = sorted(tables.keys() - copy["tables"].keys())
        axes = sorted(n for n in tables.keys() & copy["tables"].keys()
                      if [tables[n][k] for k in "hv"] != [copy["tables"][n][k] for k in "hv"])
    fields = {"name": "", "status": "candidate", "evidence": "", **found, "converted_rom": copy["romVersion"] if copy else "", "gears": count,
              "engine_limit": engine, "stock_nm": round(top), "bmw_nm": 0, "bmw_nm_rpm": [0, 0], "bmw_kw": 0, "bmw_kw_rpm": [0, 0], "red_line": round(max(map(max, find(tables, RPM_LIMIT)["rows"]))),
              "conversion_axes": list(axes), "conversion_missing": list(missing), "conversion_resampled": list(moved)}
    unknown = [] if found["transmission"] in GEARBOXES else [
        f"NOT KNOWN which gearbox BM3 means by \"{found['transmission']}\". gears and engine_limit are a guess. Nothing can be written with it."]
    notes = [*unknown, f"The gear tables have rows up to {gears:g}.",
             "Maximum torque limits in this map: " + ", ".join(sorted(n for n in tables if n.startswith("KL_MDKMX_ATL_")))]
    if copy:
        changed = sorted(n for n in tables.keys() & copy["tables"].keys() if not same(tables[n], tables[n]["rows"], copy["tables"][n]["rows"]))
        slots = sorted(f"{n}_MAP{s}" for n in SWITCHABLE for s in (2, 3, 4) if f"{n}_MAP{s}" not in copy["tables"])
        if moved:
            notes += ["Slots 2 to 4 would miss stock between points:", *("  " + words for _, words in resampled(filled, stock))]
        notes += ["Values that the conversion changed: " + (", ".join(changed) or "none"),
                  "Slot tables that the tools expect and the conversion lacks: " + (", ".join(slots) or "none")]
    else:
        notes.append("Without the converted copy the lines about the conversion are not filled in.")
    return fields, notes


def curve_table(config, points):
    """What a config permits, in Nm and kW, from the config alone. Refuses what a plan would refuse."""
    lines, gears = [], range(1, config["car"]["gears"] + 1)
    for index, slot in enumerate(config["slot"], 1):
        lines.append(f"Map {index}: {slot['role']}" + ("" if "torque" in slot else ". No curve: 550 Nm under the shared limit"))
        if "torque" not in slot:
            continue
        curve = slot["torque"]
        inside = sorted({x for x in (*points, *curve["rpm"], config["car"]["red_line"]) if 1000 <= x <= config["car"]["red_line"]})
        full = [torque({"rpm": curve["rpm"], "nm": curve["nm"]}, 0, x) for x in inside]
        power, rpm = peak_power(inside, full)
        need(power <= MAX_KW + KW_TOLERANCE, f"Map {index}: {power:.1f} kW near {rpm:.0f} rpm is above the project's limit.")
        lines.append("  rpm      " + "".join(f"{x:6.0f}" for x in points))
        shares = {}
        for gear in gears:
            shares.setdefault(curve.get(f"gear{gear}", 1), []).append(str(gear))
        for share, names in shares.items():
            label = "gear " + (names[0] if len(names) == 1 else f"{names[0]}-{names[-1]}" if int(names[-1]) - int(names[0]) == len(names) - 1
                               else ",".join(names))
            lines.append(f"  {label:<9}" + "".join(f"{torque({**curve, 'gear0': share}, 0, x):6.0f}" for x in points) + "  Nm")
        lines.append("  power    " + "".join(f"{torque(curve, 0, x) * x / 9549.3:6.0f}" for x in points) + f"  kW, top {power:.0f} at {rpm:.0f}")
    return lines


def report(plan, now=None, asked=None):
    """A readable summary without map, revision or account identifiers."""
    lines = [f"Plan {plan['plan_id']} for \"{plan['config']}\""]
    if plan["action"] == "create":
        return "\n".join(lines + ["Convert the stock map to a new CustomROM copy and name it. "
                                  "Table values follow in a second plan."])
    for name, rows in plan["tables"].items():
        table = now["tree"]["tables"][name]
        pairs = [(a, b) for old, new in zip(table["rows"], rows) for a, b in zip(old, new)]
        moved = [(a, b) for a, b in pairs if abs(a - b) > table["factor"] * 0.51]
        low, high = (f(b - a for a, b in moved) for f in (min, max))
        lines.append(f"  {name} ({table['name']}): {len(moved)} of {len(pairs)} cells, "
                     f"{low:+.4g} to {high:+.4g} {table['units']}".rstrip(" -"))
    for index, changed in plan["settings"].items():
        lines.append(f"  slot {index} settings: " + ", ".join(f"{k}={v}" for k, v in changed.items()))
    for index in range(1, 2 + len(now["settings"].get("multiMapConfigs") or [])):
        after = {**slot_settings(now["settings"], index), **plan["settings"].get(str(index), {})}
        if off := [name for name, key in SWITCHES.items() if plain(after.get(key)) == "true"]:
            where = "Switched off after this" if index == 1 else f"Slot {index}'s own settings also switch off"
            lines.append(f"  {where}: " + ", ".join(
                name + ("" if name in (asked or ()) else " (NOT asked for by the config, set in BM3)") for name in off))
            if index > 1:
                lines.append("    We do not know whether BM3 follows that switch in a slot other than 1.")
    lines += ["  Not exactly stock between points: " + words for words in plan["deviations"]]
    if plan["replaces"]:
        old = " ".join((plan["replaces"]["desc"] or "no description").split())
        lines.append(f"  REPLACES in BM3: version {plan['replaces']['version']}, \"{old[:160]}\"")
    if plan["note"]:
        lines.append(f"  Map version {plan['note']['version']} and this description:")
        lines += ["    | " + line for line in plan["note"]["desc"].splitlines()]
    if not plan["tables"] and not plan["settings"] and not plan["note"]:
        lines.append("  No changes. The map already matches the config.")
    return "\n".join(lines)
