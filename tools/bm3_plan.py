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
SLOT_COUNT = "MAPSWITCH_MODES"
ANTILAG = "ANTILAG_MAPACTIVATION"
CONVERSION_CHANGES = {"KWBNMXALU"}  # Seen to differ right after BM3's own conversion, 2027-01-01
GEARS = range(1, 7)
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
    need(set(config) == {"name", "status", "base", "slot"}, "Expected name, status, base and slot.")
    need(isinstance(config["name"], str) and re.fullmatch(r"[\w .-]{3,60}", config["name"]),
         "Expected a short map name.")
    need(config["status"] in ("draft", "approved"), "Status is draft or approved.")
    need(config["base"] == "stock", "Only the stock map is supported as a base.")
    slots = config["slot"]
    need(isinstance(slots, list) and 1 <= len(slots) <= 4, "Expected one to four slots.")
    for index, slot in enumerate(slots, 1):
        need(isinstance(slot, dict) and {"role"} <= set(slot) <= {"role", "torque_nm", "reduction_pct"},
             f"Slot {index}: unexpected fields.")
        need(isinstance(slot["role"], str) and slot["role"], f"Slot {index}: missing role.")
        if "torque_nm" in slot:
            check_torque(index, slot["torque_nm"])
        cuts = slot.get("reduction_pct", {})
        need(isinstance(cuts, dict) and set(cuts) <= {f"gear{g}" for g in GEARS}
             and all(type(v) is int and v in range(0, 90, 5) for v in cuts.values()),
             f"Slot {index}: reductions are 0 to 85 % in steps of 5 for gear1 to gear6.")
    return config


def check_torque(index, curve):
    need(isinstance(curve, dict) and set(curve) == {"rpm", *(f"gear{g}" for g in GEARS)},
         f"Slot {index}: torque_nm needs rpm and gear1 to gear6.")
    rpm = curve["rpm"]
    need(isinstance(rpm, list) and len(rpm) >= 2 and all(map(number, rpm))
         and all(a < b for a, b in zip(rpm, rpm[1:])), f"Slot {index}: rpm must increase.")
    for gear in GEARS:
        values = curve[f"gear{gear}"]
        need(isinstance(values, list) and len(values) == len(rpm)
             and all(number(v) and v > 0 for v in values),
             f"Slot {index}: gear{gear} needs one positive value per rpm point.")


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


def gear_rows(table, rows, curve, ceiling):
    """Write gears 1 to 6. A value above the stock limit is refused, never clipped."""
    rows = [list(row) for row in rows]
    for gear in GEARS:
        need(gear in table["v"], f"{table['name']}: gear {gear} is not on the axis.")
        for column, rpm in enumerate(table["h"]):
            value = interpolate(curve["rpm"], curve[f"gear{gear}"], rpm)
            stock = min(value_at(limit, rpm, gear) for limit in ceiling)
            need(value <= stock + 0.05, f"Gear {gear} at {rpm} rpm: {value:.0f} Nm is above the "
                 f"stock limit of {stock:.0f} Nm. This tool only lowers torque.")
            rows[table["v"].index(gear)][column] = quantize(table, value)
    return rows


def check_base(tree, stock):
    """Refuse a map whose shared tables are not the stock ones."""
    drift = [name for name, table in stock["tables"].items()
             if name in tree["tables"] and name not in (*GEAR_LIMITS, *CONVERSION_CHANGES)
             and ((table["h"], table["v"]) != (tree["tables"][name]["h"], tree["tables"][name]["v"])
                  or not same(table, table["rows"], tree["tables"][name]["rows"]))]
    need(not drift, "Not a clean copy of stock. These tables differ: " + ", ".join(sorted(drift)[:8]))


def target_tables(config, tree, stock):
    """Every table value the config demands, whether or not it differs today."""
    check_base(tree, stock)
    tables, slots = tree["tables"], config["slot"]
    ceiling = [find(stock["tables"], name) for name in (*GEAR_LIMITS, ENGINE_LIMIT)]
    wanted = {SLOT_COUNT: [[len(slots)]], ANTILAG: [[0] * len(find(tables, ANTILAG)["rows"][0])],
              **{name: find(stock["tables"], name)["rows"] for name in GEAR_LIMITS}}
    for index in range(2, len(slots) + 1):
        wanted.update(slot_copy({**tables, **stock["tables"]}, index))
    for index, slot in enumerate(slots, 1):
        if "torque_nm" in slot:
            for name in GEAR_LIMITS:
                name += "" if index == 1 else f"_MAP{index}"
                wanted[name] = gear_rows(tables[name], wanted[name], slot["torque_nm"], ceiling)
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
        # Unset is not off here: conversion enables AntiLag with default settings.
        if index == 1 and str(current.get("antiLagCustom")).lower() != "false":
            changed["antiLagCustom"] = "false"
        if changed:
            changes[str(index)] = changed
    return changes


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:12]


def with_id(plan):
    return {**plan, "plan_id": digest(plan)}


def find_map(maps, name):
    """The config's own map, or None. Refuses anything a tuner or BM3 made."""
    found = [m for m in maps if m["name"] == name]
    need(len(found) <= 1, "More than one map has this name.")
    if not found:
        return None
    target = found[0]
    need(target.get("customRom") and not target.get("stock"), "The named map is not a CustomROM copy.")
    need(not (target.get("mapRequestId") or target.get("tunerId") or target.get("exportBlocked")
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


def plan_change(config, target, tree, stock, settings):
    tables, changes = tree["tables"], {}
    for name, rows in sorted(target_tables(config, tree, stock).items()):
        if not same(tables[name], rows, tables[name]["rows"]):
            changes[name] = rows
    return with_id({"action": "change", "config": config["name"], "map": target["id"],
                    "revision": tree["saveId"], "tables": changes,
                    "settings": target_settings(config, settings),
                    "settings_base": digest(settings)})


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
    problems = []
    count = 1 + len(before.get("multiMapConfigs") or [])
    for index in range(1, count + 1):
        expected = {**slot_settings(before, index), **plan["settings"].get(str(index), {})}
        actual = slot_settings(after, index)
        problems += [f"slot {index}: setting {key}" for key in sorted(expected.keys() | actual.keys())
                     if str(expected.get(key)).lower() != str(actual.get(key)).lower()]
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
    if not plan["tables"] and not plan["settings"]:
        lines.append("  No changes. The map already matches the config.")
    return "\n".join(lines)
