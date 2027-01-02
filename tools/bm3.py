"""Owner-approved BM3 map work from a config in maps/. It cannot flash a car.

login   read a sign-in link from standard input and open a session
status  show whether the session is alive and what the gate refused
pull    save one map's tables and settings as JSON outside the repository
plan    show exactly what a config would change, with a plan ID
channels  show which log channels a list in logging/ selects, and save them if approved
apply   make one approved plan's changes, then read everything back
logout  end the session
"""
import argparse
import json
import os
from pathlib import Path
import sys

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


def note_for(config):
    return planner.changelog_note(CHANGELOG.read_text(encoding="utf-8"), config["name"])


def build(config):
    """Plan against the account as it is now. Returns the plan and what it was based on."""
    everything = maps()
    target = planner.find_map(everything, config["name"], (read("GET", "/tunerconfig") or {}).get("id"))
    if target is None:
        return planner.plan_create(config, everything), None
    now = {"map": target, "tree": tree(target["id"]), "settings": settings(target["id"])}
    stock = tree(planner.find_stock(everything)["id"])
    return planner.plan_change(config, target, now["tree"], stock, now["settings"], note_for(config)), now


def create(config, plan):
    write("/map/crom", {"id": plan["map"]})
    added = [m for m in maps() if m["id"] not in plan["maps"]]
    if len(added) != 1 or not added[0].get("customRom"):
        raise session.SessionError("The conversion did not produce one new CustomROM map. Look in the app.")
    copy = added[0]
    write("/map/rename", {"id": copy["id"], "name": config["name"], "desc": copy.get("desc"),
                          "version": copy.get("version")})
    if planner.find_map(maps(), config["name"]) is None:
        raise session.SessionError("The copy exists but was not renamed.")
    return []


def change(config, plan, now):
    target, before, note = now["map"], now["tree"], plan["note"]
    if plan["tables"]:
        data = {before["tables"][name]["ext"]: {
            "def": {"extId": before["tables"][name]["ext"]},
            "rows": [{"values": row} for row in rows],
            "vAxis": {"values": before["tables"][name]["v"]},
            "hAxis": {"values": before["tables"][name]["h"]}} for name, rows in plan["tables"].items()}
        saved = write("/map/v2/saveall", {
            "mapName": target["name"], "mapDesc": note["desc"], "mapVersion": note["version"],
            "mapId": target["id"], "newMap": False, "newVersion": True,
            "versionComments": f"{note['comment']} Plan {plan['plan_id']}", "tableTree": {"tableData": data}})
        if not saved or not saved.get("id") or saved.get("error"):
            raise session.SessionError("BM3 reported a failed save. Read the map before retrying.")
    for index, changed in plan["settings"].items():
        write("/map/saveconfig", {"id": target["id"], "activeSlot": int(index),
              "mapConfig": {**planner.slot_settings(now["settings"], int(index)), **changed}})
    if note and not plan["tables"]:
        write("/map/rename", {"id": target["id"], "name": target["name"], "desc": note["desc"],
                              "version": note["version"]})
    after = next(m for m in maps() if m["id"] == target["id"])
    described = not note or (after["name"] == target["name"] and not planner.note_differs(note, after))
    return (planner.verify(before, tree(target["id"]), plan)
            + planner.verify_settings(now["settings"], settings(target["id"]), plan)
            + ([] if described else ["the map's name, version or description"]))


def log_channels():
    """All channels BM3 offers for the car, marked with what the account logs, and the IDs in its own list."""
    vins = {m["vin"] for m in maps() if m.get("vin")}
    if len(vins) != 1:
        raise session.SessionError("Expected exactly one car in the account.")
    vin = vins.pop()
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
    write("/updatelogchannels", plan["payload"])
    problems = bm3_channels.verify(plan, log_channels()[0])
    print("READBACK DOES NOT MATCH.\n  " + "\n  ".join(problems[:20]) if problems else "Saved and read back.")
    return 1 if problems else 0


def outside(path):
    path = path.resolve()
    if path == ROOT or ROOT in path.parents:
        raise session.SessionError("Map data stays outside the repository.")
    return path


def run(args):
    if args.command == "login":
        session.start(sys.stdin.read())
        print("Signed in. The session ends with logout, after 12 idle hours, or with the container.")
    elif args.command == "status":
        print(json.dumps(session.request({"op": "status"})["data"], indent=2))
    elif args.command == "logout":
        ended = session.request({"op": "logout"})["data"]
        print("Signed out." if ended else "The browser closed, but BM3 still answered as signed in.")
        return 0 if ended else 1
    elif args.command == "channels":
        return channels(args)
    elif args.command == "pull":
        path = outside(args.out)
        found = [m for m in maps() if m["name"] == args.map]
        if len(found) != 1:
            raise session.SessionError("Expected exactly one map with this name.")
        data = {**tree(found[0]["id"]), "settings": settings(found[0]["id"])}
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as stream:
            json.dump(data, stream)
        print(f"Saved {len(data['tables'])} tables.")
    else:
        config = planner.load_config(args.config.read_text(encoding="utf-8"))
        if args.command == "plan" and args.copy:
            copy, stock = (json.loads(p.read_text()) for p in (args.copy, args.stock))
            plan, now = planner.plan_change(config, {"id": "offline"}, copy, stock, copy["settings"], note_for(config)), {"tree": copy}
            print("Offline preview. The ID holds only if the live copy and its settings are identical.")
        else:
            plan, now = build(config)
        print(planner.report(plan, now and now["tree"]))
        if args.command == "plan":
            return 0
        if config["status"] != "approved" or args.approve != plan["plan_id"]:
            raise session.SessionError("Not applied. The config must be approved and the ID must match this plan.")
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
