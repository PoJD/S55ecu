"""Choose the account's log channels from a list in logging/. Pure logic, no network.

The app shows and logs what the account has selected. Limits are the web app's own.
"""
import re
import tomllib

from bm3_plan import PlanError, need, with_id

LIMITS = {"standard": 57, "ram": 83}


def key(name):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"^\((?:RAM|BM3)\)", "", name.strip()).casefold())


def load_wishes(text):
    try:
        wishes = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise PlanError(f"Invalid TOML: {error}") from error
    need(set(wishes) == set(LIMITS) and all(
        isinstance(names, list) and names and all(isinstance(n, str) and key(n) for n in names)
        and len({key(n) for n in names}) == len(names) for names in wishes.values()),
         "Expected standard and ram lists of unique channel names.")
    return wishes


def kind(channel):
    return "ram" if channel.get("ram") else "standard"


def plan_channels(wishes, channels, listed=()):
    """Select the wished channels that exist and fit. Everything else goes off."""
    need(channels, "BM3 offers no log channels for this car.")
    chosen, missing, too_big = set(), [], []
    for group, limit in LIMITS.items():
        mine = [c for c in channels if kind(c) == group]
        need(all(type(c.get("bytes")) is int and c["bytes"] > 0 and c.get("pid") for c in mine),
             "A channel has no size or ID.")
        used = sum(c["bytes"] for c in mine if c.get("required"))
        chosen |= {c["pid"] for c in mine if c.get("required")}
        for name in wishes[group]:
            found = [c for c in mine if key(c["name"]) == key(name)]
            for preferred in ("selected", "def"):  # BM3 lists some names twice.
                found = [c for c in found if c.get(preferred)] or found if len(found) > 1 else found
            if len(found) != 1:
                missing.append(name)
            elif found[0]["pid"] not in chosen:
                if used + found[0]["bytes"] <= limit:
                    used += found[0]["bytes"]
                    chosen.add(found[0]["pid"])
                else:
                    too_big.append(name)
    on = sorted(c["name"] for c in channels if c["pid"] in chosen)
    off = sorted(c["name"] for c in channels if c.get("selected") and c["pid"] not in chosen)
    plan = with_id({"action": "channels", "select": sorted(chosen),
                    "writes": [["/updatelogchannels", payload(channels, set(listed), chosen)]]})
    return {**plan, "channels": channels, "on": on, "off": off, "missing": missing, "too_big": too_big}


def core(plan):
    """The part the plan ID covers."""
    return {key: plan[key] for key in ("action", "select", "writes", "plan_id")}


def payload(channels, listed, chosen):
    """The account's whole list in one save, as the web app sends it when its page closes.

    BM3 accepted RAM channels on 2027-01-02 but did not store them, either way of sending.
    The owner's dashboard stays as it is, except for channels that go off.
    """
    return {"channels": [
        {**c, "selected": c["pid"] in chosen, "showInDash": bool(c["pid"] in chosen and c.get("showInDash"))}
        for c in channels if c["pid"] in listed or c["pid"] in chosen]}


def verify(plan, after):
    selected = {c["pid"] for c in after if c.get("selected")}
    return [f"channel {c['name']}" for c in plan["channels"]
            if (c["pid"] in selected) != (c["pid"] in set(plan["select"]))]


def report(plan):
    lines = [f"Plan {plan['plan_id']} for log channels"]
    for label, names in (("on", plan["on"]), ("turned off", plan["off"]),
                         ("not offered", plan["missing"]), ("does not fit", plan["too_big"])):
        lines += [f"  {label} ({len(names)}): " + ", ".join(names)] if names else []
    return "\n".join(lines)
