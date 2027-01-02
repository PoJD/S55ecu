"""Owner-approved BM3 map work from a config in maps/. It cannot flash a car.

login   read a sign-in link from standard input and open a session
status  show whether the session is alive and what the gate refused
pull    save one map's tables and settings as JSON outside the repository
logs    download the datalogs a folder does not have yet
compare  count the differences between two pulled maps, without showing values
plan    show exactly what a config would change, with a plan ID
channels  show which log channels a list in logging/ selects, and save them if approved
table   show what a config permits, in Nm and kW. Needs no account
car     draft a profile for another car from its pulled stock map
apply   make one approved plan's changes, then read everything back
logout  end the session
"""
import argparse
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import warnings
from urllib.parse import quote

import bm3_channels
import bm3_plan as planner
import bm3_session as session

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = ROOT / "CHANGELOG.md"


def read(method, path, data=None):
    answer = session.request({"op": "read", "method": method, "path": path, "data": data})
    if answer["status"] != 200:
        raise session.SessionError(f"BM3 refused a read ({answer['status']}).")
    return answer["data"]


def write(path, data):
    answer = session.request({"op": "write", "path": path, "data": data})
    if answer["status"] != 200:
        raise session.SessionError(f"BM3 refused {path} ({answer['status']}). Read the map before retrying.")
    return answer["data"]


def maps():
    found = read("GET", "/maps")
    if not found:
        raise session.SessionError("The account shows no maps. The session is not signed in.")
    return found


def tree(map_id):
    data = session.request({"op": "tree", "map": map_id})["data"]
    if data.get("error"):
        raise session.SessionError("BM3 does not open this map for editing.")
    return data


def settings(map_id):
    data = read("GET", f"/mapconfig/{map_id}")
    return {key: data.get(key) for key in ("mapConfig", "multiMapConfigs")}


def own_profile():
    return (read("GET", "/tunerconfig") or {}).get("id")


def note_for(config):
    return planner.map_note(config, CHANGELOG.read_text(encoding="utf-8"))


def build(config):
    """Plan against the account as it is now. Returns the plan and what it was based on."""
    everything, note, known = maps(), note_for(config), config["car"]
    planner.check_gearbox(known)
    planner.check_car(known, planner.identity(planner.find_stock(everything)))
    car = planner.one_car(everything)
    target = planner.find_map(everything, config["name"], own_profile())
    stock = tree(planner.find_stock(everything)["id"])
    planner.check_tree(known, "stock map", stock, known["stock_rom"])
    if target is None:
        return planner.plan_create(config, everything, note), None
    planner.need(target.get("vin") == car and planner.find_stock(everything).get("vin") == car,
                 "The map or the stock map is not marked as this car's.")
    now = {"map": target, "tree": tree(target["id"]), "settings": settings(target["id"]), "stock": stock}
    return planner.plan_change(config, target, now["tree"], now["stock"], now["settings"], note), now


def create(config, plan):
    write(*plan["writes"][0])
    added = [m for m in maps() if m["id"] not in plan["maps"]]
    if len(added) != 1 or added[0].get("vin") != plan["car"]:
        raise session.SessionError("The conversion did not produce one new map for this car. Look in the app.")
    made, known = added[0]["id"], config["car"]
    try:
        planner.check_own(added[0], own_profile())
        # A candidate's profile cannot know the converted ROM yet. The second plan needs it.
        planner.check_copy(known, added[0], converted=bool(known["converted_rom"]))
        planner.check_tree(known, "copy", tree(made), known["converted_rom"] or added[0].get("romVersion"))
    except (session.SessionError, planner.PlanError) as error:
        raise session.SessionError(f"{error} The new copy stays in the account without our name. DO NOT FLASH it. Delete it in the app.") from error
    path, data = plan["writes"][1]
    write(path, {**data, "id": made})
    after = planner.find_map(maps(), config["name"], own_profile())
    if after is None or after["id"] != made or planner.note_differs(data, after):
        raise session.SessionError("The copy exists, but its name, version or description did not read back. Look in the app.")
    plan["made"] = made
    return []


def change(config, plan, now):
    target, note, done = now["map"], plan["note"], 0
    # BM3 has no conditional save. This narrows the gap for an edit made elsewhere to a moment.
    if next((m for m in maps() if m["id"] == target["id"]), None) != target:
        raise session.SessionError("The map changed since the plan. Nothing was written. Plan again.")
    if settings(target["id"]) != now["settings"]:  # Each settings save sends the whole set, so an old one would undo an edit.
        raise session.SessionError("The map's settings changed since the plan. Nothing was written. Plan again.")
    try:
        for path, data in plan["writes"]:
            saved = write(path, data)
            if path == "/map/v2/saveall" and (not saved or not saved.get("id") or saved.get("error")):
                raise session.SessionError("BM3 reported a failed save.")
            done += 1
    except session.SessionError as error:
        raise session.SessionError(f"{error} {done} of {len(plan['writes'])} writes were confirmed. "
                                   "DO NOT FLASH this map. Plan again to see its state.") from error
    after = next(m for m in maps() if m["id"] == target["id"])
    described = not note or (after["name"] == target["name"] and not planner.note_differs(note, after))
    return (planner.verify(now["tree"], tree(target["id"]), plan)
            + planner.verify_settings(now["settings"], settings(target["id"]), plan)
            + ([] if described else ["the map's name, version or description"]))


def log_channels():
    """All channels BM3 offers for the car, marked with what the account logs, and the IDs in its own list."""
    vin = planner.one_car(maps())
    offered = (read("GET", f"/logconfigall/{vin}") or {}).get("channels") or []
    used = {c["pid"]: c for c in (read("GET", f"/logconfig/{vin}") or {}).get("channels") or []}
    known = {c["pid"] for c in offered}
    now = [{**c, **{k: used.get(c["pid"], {}).get(k, False) for k in ("selected", "showInDash")}} for c in offered]
    return now + [c for pid, c in used.items() if pid not in known], set(used)


def channels(args):
    wishes = bm3_channels.load_wishes(args.config.read_text(encoding="utf-8"))
    plan = bm3_channels.plan_channels(wishes, *log_channels())
    print(bm3_channels.report(plan))
    if not args.approve:
        return 0
    if args.approve != plan["plan_id"]:
        raise session.SessionError("Not applied. The ID must match this plan.")
    session.request({"op": "approve", "plan": bm3_channels.core(plan)})
    write(*plan["writes"][0])
    problems = bm3_channels.verify(plan, log_channels()[0])
    print("READBACK DOES NOT MATCH.\n  " + "\n  ".join(problems[:20]) if problems else "Saved and read back.")
    return 1 if problems else 0


def covers(text, listed):
    """Rows, seconds, and whether a datalog is as long as BM3 lists it, short of 10 % or 2 s at most.

    The 67 logs up to 2027 are at most 8 % short. A log without a listed length is never whole.
    """
    times = [line.split(",")[0] for line in text.splitlines()[1:]]
    seconds = float(times[-1]) - float(times[0]) if times else 0
    return len(times), seconds, len(times) > 1 and seconds > 0 and listed > 0 and text.endswith("\n") \
        and listed - seconds <= max(2, listed * 0.1)


def logs(folder):
    """Raw datalogs, one private file each. The name holds the time in UTC and a mark of BM3's own log ID.

    A log that looks incomplete is kept as .short, is never published, and is asked for again each time.
    """
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    answer, new, short = read("GET", "/getlogs") or [], 0, 0
    for entry in answer if isinstance(answer, list) else answer.get("logs") or []:
        when, listed = entry["createdDate"][:19], float(entry.get("duration") or 0)
        mark = hashlib.sha256(entry["id"].encode()).hexdigest()[:8]
        path = folder / f"log_{re.sub(r'[ :]', '', when)}_{mark}.csv"
        if path.exists():
            if covers(path.read_bytes().decode("utf-8"), listed)[2]:
                path.chmod(0o600)
                continue
            path.replace(path.with_suffix(".short"))
        text = read("GET", f"/dlog?id={quote(entry['id'])}")
        if not isinstance(text, str) or not text.startswith("Time"):
            raise session.SessionError("A datalog did not arrive as CSV.")
        rows, seconds, whole = covers(text, listed)
        part = path.with_suffix(".part")  # A download that breaks off leaves no log behind.
        part.unlink(missing_ok=True)
        with os.fdopen(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8", newline="") as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(text)
        part.replace(path if whole else path.with_suffix(".short"))
        if whole:
            path.with_suffix(".short").unlink(missing_ok=True)
        new, short = new + whole, short + (not whole)
        print(f"{when} UTC: {rows} rows, {seconds:.0f} s, BM3 lists {listed:.0f} s" + ("" if whole else "  INCOMPLETE, kept as .short"))
    print(f"{new} new logs." + (f" {short} incomplete. Run again to retry." if short else ""))
    return 1 if short else 0


def read_link():
    """The sign-in link, without showing it. Piped input stays possible."""
    if not sys.stdin.isatty():
        return sys.stdin.read()
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            return getpass.getpass("Paste the sign-in link. It stays invisible. Then Enter: ")
        except getpass.GetPassWarning as error:
            raise session.SessionError("This terminal cannot hide the link. Use another one.") from error


def outside(path):
    path = path.resolve()
    if path == ROOT or ROOT in path.parents:
        raise session.SessionError("Map data stays outside the repository.")
    return path


def run(args):
    if args.command == "login":
        session.start(read_link())
        print("Signed in. The session ends with logout, after 12 idle hours, or with the container.")
    elif args.command == "status":
        print(json.dumps(session.request({"op": "status"})["data"], indent=2))
    elif args.command == "logout":
        ended = session.request({"op": "logout"})["data"]
        print("Signed out." if ended else "The browser closed, but BM3 still answered as signed in.")
        return 0 if ended else 1
    elif args.command == "channels":
        return channels(args)
    elif args.command == "logs":
        return logs(outside(args.out))
    elif args.command == "compare":
        print("\n".join(planner.compare(*(json.loads(path.read_text()) for path in args.files))))
    elif args.command == "table":
        print("\n".join(planner.curve_table(planner.load_config(args.config.read_text(encoding="utf-8")), args.at)))
    elif args.command == "car":
        stock, copy = (json.loads(p.read_text()) if p else None for p in (args.stock, args.copy))
        if "identity" not in stock:
            raise session.SessionError("Pull the stock map again. This file does not say which car it is from.")
        fields, notes = planner.draft_car(stock["identity"], stock, copy)
        print("# Draft. Fill in name and evidence, and check every line: docs/another-car.md.")
        print("\n".join(f"{key} = {json.dumps(value)}" for key, value in fields.items()))
        print("\n".join("# " + note for note in notes))
    elif args.command == "pull":
        path = outside(args.out)
        found = [m for m in maps() if m["name"] == args.map]
        if len(found) != 1:
            raise session.SessionError("Expected exactly one map with this name.")
        data = {**tree(found[0]["id"]), "settings": settings(found[0]["id"]), "identity": planner.identity(found[0]),
                "map": {k: found[0].get(k) for k in ("engineType", "transmission", "fullVehicleString", "romVersion", "desc", "version")}}
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600), "w") as stream:
            os.fchmod(stream.fileno(), 0o600)  # The file may be an old one with wider permissions.
            stream.truncate()
            json.dump(data, stream)
        print(f"Saved {len(data['tables'])} tables.")
    else:
        config = planner.load_config(args.config.read_text(encoding="utf-8"))
        if args.command == "plan" and args.copy:
            copy, stock = (json.loads(p.read_text()) for p in (args.copy, args.stock))
            if "identity" not in stock or "identity" not in copy:
                raise session.SessionError("An older pull does not say which car it is from. Pull both maps again.")
            planner.check_car(config["car"], stock["identity"])
            planner.check_copy(config["car"], copy["identity"])
            now = {"tree": copy, "stock": stock, "settings": copy["settings"]}
            offline = {"id": "offline", "vin": "offline", "name": config["name"], **copy["map"]}
            plan = planner.plan_change(config, offline, copy, stock, copy["settings"], note_for(config))
            print("Offline preview of the values. Its ID approves nothing. The live plan has its own.")
        else:
            plan, now = build(config)
        print(planner.report(plan, now, config.get("switched_off")))
        print(f"  Car: {config['car']['name'] or 'no name yet'}. Profile: {config['car']['status']}. {config['car']['evidence']}")
        if args.command == "plan":
            return 0
        if config["status"] != "approved" or args.approve != plan["plan_id"]:
            raise session.SessionError("Not applied. The config must be approved and the ID must match this plan.")
        if config["car"]["status"] == "candidate" and not args.unproven:
            raise session.SessionError("Not applied. Nobody has confirmed this car's profile. Read docs/another-car.md. "
                                       "To go first, at your own risk, add --unproven.")
        session.request({"op": "approve", "plan": plan})
        problems = create(config, plan) if now is None else change(config, plan, now)
        if problems:
            print("READBACK DOES NOT MATCH. Do not flash.\n  " + "\n  ".join(problems[:20]))
            return 1
        print("Applied and read back. Flashing is the owner's step.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("login", "status", "logout"):
        commands.add_parser(name)
    pull = commands.add_parser("pull")
    pull.add_argument("map")
    pull.add_argument("--out", type=Path, required=True)
    saved = commands.add_parser("logs")
    saved.add_argument("--out", type=Path, required=True)
    compared = commands.add_parser("compare")
    compared.add_argument("files", type=Path, nargs=2)
    chosen = commands.add_parser("channels")
    chosen.add_argument("config", type=Path)
    chosen.add_argument("--approve", metavar="PLAN_ID")
    plan = commands.add_parser("plan")
    plan.add_argument("config", type=Path)
    plan.add_argument("--copy", type=Path, help="pulled CustomROM copy, for an offline preview")
    plan.add_argument("--stock", type=Path, help="pulled stock map, for an offline preview")
    apply = commands.add_parser("apply")
    apply.add_argument("config", type=Path)
    apply.add_argument("--approve", required=True, metavar="PLAN_ID")
    apply.add_argument("--unproven", action="store_true", help="the car's profile is a candidate, and that is known")
    table = commands.add_parser("table")
    table.add_argument("config", type=Path)
    table.add_argument("--at", type=lambda text: [float(x) for x in text.split(",")], default=[*range(1500, 7500, 500)],
                       metavar="RPM,RPM", help="engine speeds, such as the axis your map editor shows")
    car = commands.add_parser("car")
    car.add_argument("stock", type=Path)
    car.add_argument("copy", type=Path, nargs="?")
    args = parser.parse_args(argv)
    if args.command == "plan" and bool(args.copy) != bool(args.stock):
        parser.error("--copy and --stock go together")
    try:
        return run(args)
    except (session.SessionError, planner.PlanError, OSError, json.JSONDecodeError) as error:
        print(session.redact(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
