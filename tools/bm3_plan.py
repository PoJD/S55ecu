"""Turn a map config from maps/ into an exact, reviewable set of BM3 changes.

Pure logic: no network, no account access. A tree is the slim form that
bm3_session returns: {"saveId", "tables": {id: {ext, name, units, min, max,
factor, rows, h, v}}}.
"""
import hashlib
import json
import re
import tomllib

GEAR_LIMITS = ("KF_MDKMAX_GANG_MOD1", "KF_MDKMAX_GANG_MOD2")
ENGINE_LIMIT = "KL_MDKMX_ATL_HS"  # Maximum Torque Limit (6MT), shared by all slots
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
CONVERSION_CHANGES = {"KWBNMXALU"}  # Seen to differ right after BM3's own conversion, 2027-01-01
# 550 Nm is BMW's own peak for this car and for the M2 CS, so the torque monitoring
# tables stay stock. 350 kW is the project's limit. BMW rates the M2 CS at 331 kW.
MAX_NM = 550
MAX_KW = 350
GEARS = range(1, 7)
# The exhaust has no particulate filter and 200-cell catalysts. The owner keeps these
# monitors, and the speed limiter, off in every map. Without that the car enters limp mode.
HARDWARE_OFF = ("dpCelOff", "opfOff", "vmaxOff")
GEAR_KEYS = dict(zip(GEARS, ("1st", "2nd", "3rd", "4th", "5th", "6th")))


class PlanError(ValueError):
    """The config or the map does not allow a safe plan."""


def need(condition, message):
    if not condition:
        raise PlanError(message)


def number(value):
    return type(value) in (int, float)


def load_config(text):
    try:
        config = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise PlanError(f"Invalid TOML: {error}") from error
    need({"name", "status", "base", "slot"} <= set(config) <= {"name", "status", "base", "slot", "pedal", "display"},
         "Expected name, status, base, slot and optionally pedal and display.")
    need(config.get("pedal", "sport") == "sport", "pedal is sport or absent.")
    need(isinstance(config["name"], str) and re.fullmatch(r"[\w .-]{3,60}", config["name"]),
         "Expected a short map name.")
    need(config["status"] in ("draft", "approved"), "Status is draft or approved.")
    need(config["base"] == "stock", "Only the stock map is supported as a base.")
    display = config.get("display", {"power_ps": 480, "torque_nm": 640})
    need(isinstance(display, dict) and set(display) == {"power_ps", "torque_nm"}
         and all(type(v) is int and v / 8 in SCALE_STEPS for v in display.values()),
         "display takes power_ps and torque_nm, as scales the car knows, such as 480 or 560.")
    slots = config["slot"]
    need(isinstance(slots, list) and 1 <= len(slots) <= 4, "Expected one to four slots.")
    for index, slot in enumerate(slots, 1):
        need(isinstance(slot, dict) and {"role"} <= set(slot) <= {"role", "torque", "reduction_pct"},
             f"Slot {index}: unexpected fields.")
        need(isinstance(slot["role"], str) and slot["role"], f"Slot {index}: missing role.")
        if "torque" in slot:
            check_torque(index, slot["torque"])
        cuts = slot.get("reduction_pct", {})
        need(isinstance(cuts, dict) and set(cuts) <= {f"gear{g}" for g in GEARS}
             and all(type(v) is int and v in range(0, 90, 5) for v in cuts.values()),
             f"Slot {index}: reductions are 0 to 85 % in steps of 5 for gear1 to gear6.")
    return config


def check_torque(index, curve):
    name, shares = f"Slot {index}", {f"gear{g}" for g in GEARS}
    need(isinstance(curve, dict) and {"rpm", "nm"} <= set(curve) <= {"rpm", "nm"} | shares,
         f"{name}: torque takes rpm, nm and gear1 to gear6.")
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
    need(value <= MAX_NM and value * rpm / 9549 <= MAX_KW + 0.5,
         f"Gear {gear} at {rpm:.0f} rpm: {value:.0f} Nm is above the project's limit.")
    return value


def gear_rows(table, rows, curve):
    """Write gears 1 to 6. Neutral and unused rows keep their values."""
    rows = [list(row) for row in rows]
    for gear in GEARS:
        need(gear in table["v"], f"{table['name']}: gear {gear} is not on the axis.")
        rows[table["v"].index(gear)] = [quantize(table, torque(curve, gear, rpm)) for rpm in table["h"]]
    return rows


def engine_rows(config, stock):
    """Open the shared 6MT limit only as far as the slots' own curves need."""
    limit = find(stock["tables"], ENGINE_LIMIT)
    curves = [slot["torque"] for slot in config["slot"] if "torque" in slot]
    return [[quantize(limit, max([old, *(torque(c, g, rpm) for c in curves for g in GEARS)]))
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


def check_base(tree, stock):
    """Refuse a map whose shared tables are not the stock ones."""
    drift = [name for name, table in stock["tables"].items()
             if name in tree["tables"] and name not in (*GEAR_LIMITS, ENGINE_LIMIT, *PEDAL_TABLES, *TORQUE_SCALES, POWER_SCALE,
                                                              *CONVERSION_CHANGES)
             and ((table["h"], table["v"]) != (tree["tables"][name]["h"], tree["tables"][name]["v"])
                  or not same(table, table["rows"], tree["tables"][name]["rows"]))]
    need(not drift, "Not a clean copy of stock. These tables differ: " + ", ".join(sorted(drift)[:8]))


def target_tables(config, tree, stock):
    """Every table value the config demands, whether or not it differs today."""
    check_base(tree, stock)
    tables, slots = tree["tables"], config["slot"]
    wanted = {SLOT_COUNT: [[len(slots)]], ANTILAG: [[0] * len(find(tables, ANTILAG)["rows"][0])],
              **{name: find(stock["tables"], name)["rows"] for name in GEAR_LIMITS},
              ENGINE_LIMIT: engine_rows(config, stock), **pedal_rows(config, stock)}
    for index in range(2, len(slots) + 1):
        wanted.update(slot_copy({**tables, **stock["tables"]}, index))
    for index, slot in enumerate(slots, 1):
        if "torque" in slot:
            for name in GEAR_LIMITS:
                name += "" if index == 1 else f"_MAP{index}"
                wanted[name] = gear_rows(tables[name], wanted[name], slot["torque"])
    if display := config.get("display"):
        wanted.update({name: [[display["torque_nm"] / 8]] for name in TORQUE_SCALES})
        for index in range(1, len(slots) + 1):
            wanted[POWER_SCALE + ("" if index == 1 else f"_MAP{index}")] = [[display["power_ps"] / 8]]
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
    """Torque By Gear per slot, and AntiLag off. Other settings stay as they are."""
    changes = {}
    for index, slot in enumerate(config["slot"], 1):
        current, cuts = slot_settings(settings, index), slot.get("reduction_pct", {})
        wanted = {f"boostRedux{key}": cuts.get(f"gear{gear}", 0) for gear, key in GEAR_KEYS.items()}
        wanted["boostReduxEnabled"] = any(wanted.values())
        changed = {k: v for k, v in wanted.items() if plain(current.get(k)) != plain(v)}
        if index == 1:
            changed.update({k: True for k in HARDWARE_OFF if plain(current.get(k)) != "true"})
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
    target = found[0]
    need(target.get("customRom") and not target.get("stock"), "The named map is not a CustomROM copy.")
    need(not (target.get("mapRequestId") or target.get("tunerId") not in (None, "", own_profile) or target.get("exportBlocked")
              or target.get("locked")), "The named map belongs to a tuner or is protected.")
    return target


def find_stock(maps):
    found = [m for m in maps if m.get("stock") and not m.get("customRom")]
    need(len(found) == 1, "Expected exactly one stock map.")
    return found[0]


def plan_create(config, maps):
    stock = find_stock(maps)
    return with_id({"action": "create", "config": config["name"], "map": stock["id"],
                    "revision": stock.get("saveId"), "maps": sorted(m["id"] for m in maps)})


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


def note_differs(note, target):
    """BM3 may change line ends and outer blanks. The words must be equal."""
    return (note["desc"].split(), note["version"]) != ((target.get("desc") or "").split(), target.get("version"))


def plan_change(config, target, tree, stock, settings, note):
    tables, changes = tree["tables"], {}
    for name, rows in sorted(target_tables(config, tree, stock).items()):
        if not same(tables[name], rows, tables[name]["rows"]):
            changes[name] = rows
    plan = with_id({"action": "change", "config": config["name"], "tables": changes,
                    "settings": target_settings(config, settings),
                    "start": digest([tables, settings]),
                    "note": note if changes or note_differs(note, target) else None})
    # Outside the ID. It binds to all content before and after the change, not to BM3's
    # names for them, so the owner can approve the change before the copy exists.
    return {**plan, "map": target["id"], "revision": tree["saveId"]}


def verify(before, after, plan):
    """Compare a fresh readback with the plan, including all tables left alone."""
    problems = []
    if before["tables"].keys() != after["tables"].keys():
        return ["The set of tables changed."]
    for name, old in before["tables"].items():
        new = after["tables"][name]
        if (old["h"], old["v"]) != (new["h"], new["v"]):
            problems.append(f"{name}: an axis changed")
        if not same(old, plan["tables"].get(name, old["rows"]), new["rows"]):
            problems.append(f"{name}: " + ("does not match the plan" if name in plan["tables"]
                                           else "changed without being planned"))
    return problems


def verify_settings(before, after, plan):
    """BM3 stamps each save and fills slots 2 to 4 from slot 1. Anything else is a problem."""
    problems = []
    count = 1 + len(before.get("multiMapConfigs") or [])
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


def report(plan, tree=None):
    """A readable summary without map, revision or account identifiers."""
    lines = [f"Plan {plan['plan_id']} for \"{plan['config']}\""]
    if plan["action"] == "create":
        return "\n".join(lines + ["Convert the stock map to a new CustomROM copy and name it. "
                                  "Table values follow in a second plan."])
    for name, rows in plan["tables"].items():
        table = tree["tables"][name]
        pairs = [(a, b) for old, new in zip(table["rows"], rows) for a, b in zip(old, new)]
        moved = [(a, b) for a, b in pairs if abs(a - b) > table["factor"] * 0.51]
        low, high = (f(b - a for a, b in moved) for f in (min, max))
        lines.append(f"  {name} ({table['name']}): {len(moved)} of {len(pairs)} cells, "
                     f"{low:+.4g} to {high:+.4g} {table['units']}".rstrip(" -"))
    for index, changed in plan["settings"].items():
        lines.append(f"  slot {index} settings: " + ", ".join(f"{k}={v}" for k, v in changed.items()))
    if plan["note"]:
        lines.append(f"  Map version {plan['note']['version']} and this description from CHANGELOG.md:")
        lines += ["    | " + line for line in plan["note"]["desc"].splitlines()]
    if not plan["tables"] and not plan["settings"] and not plan["note"]:
        lines.append("  No changes. The map already matches the config.")
    return "\n".join(lines)
