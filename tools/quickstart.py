"""Put the project's maps, unchanged, into your own BM3 account. Asks before every step.

.venv/bin/python tools/quickstart.py

For an F87 M2 Competition with the manual gearbox. Read docs/quick-start.md first. It cannot
flash. The project's own exceptions, monitors and speed limiter off, are left out.
"""
from pathlib import Path
import sys

import bm3
import bm3_plan as planner
import bm3_session as session

ROOT = Path(__file__).resolve().parent.parent
CONFIG, NAME, ACCEPT = ROOT / "maps" / "road-v2.toml", "S55 Road v2 quick start", "I ACCEPT"
ATTEMPTS = 5
SUPPORTED = {"engine_type": "S55-OPF", "transmission": "Manual", "chassis": "F087", "stock_rom": "048983", "converted_rom": "020001"}
UNFINISHED = (f'\nIf your account now has "{NAME}" or an unnamed new copy of the stock map, it is NOT finished. '
              "DO NOT FLASH it. Run this again to go on, or delete it in BM3.")
DISCLAIMER = f"""
READ THIS FIRST

  This is a private experiment, not a product. There is no warranty, no support and no promise
  that it works, fits your car or is safe.
  A tune can damage the engine, clutch, gearbox and turbochargers. A failed flash can leave the
  car standing. More power may void warranty and insurance or be illegal on your roads.
  PTF, the maker of bootmod3, and BMW have nothing to do with it. This tool drives BM3's web
  app in a browser signed in as you. We do not know whether PTF's terms allow that.
  Nobody here is liable for anything that happens to you, others, the car or your account.
  You decide, you flash, you drive, you answer for it.

If you agree, and only then, type {ACCEPT}
"""


def quick_config():
    """The project's map, without what belongs to its own car only."""
    config = planner.load_config(CONFIG.read_text(encoding="utf-8"))
    version = planner.changelog_note(bm3.CHANGELOG.read_text(encoding="utf-8"), config["name"])["version"]
    for own in ("switched_off", "burble"):
        config.pop(own, None)
    roles = "\n".join(f"- Map {n}: {slot['role']}" for n, slot in enumerate(config["slot"], 1))
    return {**config, "name": NAME, "version": version,
            "description": f"{config['name']} {version}, unchanged, from the stock map. 100 RON.\n{roles}"}


def check_supported(config):
    """Only what the project itself stands for, whatever a local profile says."""
    planner.need(config["status"] == "approved", "The project's map is a draft at the moment. Quick start waits for an approved one.")
    planner.need(config["car"]["status"] != "candidate" and all(config["car"][k] == v for k, v in SUPPORTED.items()),
                 "Quick start is for the manual F87 M2 Competition only. See docs/another-car.md.")


def find_earlier(config):
    """The ID of a copy that an earlier run made, or None. Any other map of that name stops everything."""
    found = planner.find_map(bm3.maps(), NAME, bm3.own_profile())
    planner.need(not found or not planner.note_differs(bm3.note_for(config), found),
                 f'The account already has a map "{NAME}" that this version did not make. Nothing was written. Rename or delete it in BM3.')
    return found and found["id"]


def work(config, ask):
    """Two plans: make the copy, then fill it. Each needs its own typed ID, and is built again after that."""
    made = find_earlier(config)
    if made:
        print("\nAn earlier run made the copy. Going on with it.")
    for _ in range(ATTEMPTS):
        plan, now = bm3.build(config)
        planner.need((now and now["map"]["id"]) == made, "The copy is not the one this run knows. Nothing more was written. DO NOT FLASH it.")
        print("\n" + planner.report(plan, now, config.get("switched_off")))
        if not plan["writes"]:
            return True
        if ask("\nRead the plan. To carry it out, type its ID. Enter stops: ").strip() != plan["plan_id"]:
            print("Stopped. Nothing of this plan was written." + (UNFINISHED if made else ""))
            return False
        shown, (plan, now) = plan["plan_id"], bm3.build(config)
        if plan["plan_id"] != shown:
            print("\nYOUR ACCOUNT CHANGED while you were reading. Nothing was written. Here is the plan as it is now.")
            continue
        session.request({"op": "approve", "plan": plan})
        if now is None:
            bm3.create(config, plan)
            made = plan["made"]
            print("The copy is made. It is NOT ready. One more plan fills it.")
        elif problems := bm3.change(config, plan, now):
            print("READBACK DOES NOT MATCH. DO NOT FLASH this map.\n  " + "\n  ".join(problems[:20]))
            return False
        else:
            print("Done and read back.")
            return True
    print("The account keeps changing. Stopped." + (UNFINISHED if made else ""))
    return False


def main(ask=input, person=None, link=bm3.read_link):
    if not (sys.stdin.isatty() if person is None else person):
        print("A person has to read and answer this, in a terminal.", file=sys.stderr)
        return 2
    opened = False
    try:
        config = quick_config()
        check_supported(config)
        print(DISCLAIMER + f"\nState of this project: {config['car']['evidence']}\n")
        if ask("> ").strip() != ACCEPT:
            print("Stopped. Nothing was done.")
            return 2
        print("\nWhat the maps permit:\n" + "\n".join(planner.curve_table(config, [*range(2500, 7500, 500)])))
        print("\nIn BM3's e-mail copy the sign-in link. Do not open it, and show it to nobody.")
        session.start(link())
        opened = True
        done = work(config, ask)
        if done:
            print(f'\n"{NAME}" is in your account. It is NOT in the car. Go on with step 3 in docs/quick-start.md.')
        return 0 if done else 1
    except (session.SessionError, planner.PlanError, OSError) as error:
        print(session.redact(error) + (UNFINISHED if opened else ""), file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print("\nStopped." + (UNFINISHED if opened else ""))
        return 2
    finally:
        if opened:
            try:
                ended = session.request({"op": "logout"})["data"]
            except session.SessionError:
                ended = False
            print("Signed out." if ended else "The session ended without a sign-out. Sign out in BM3 as well.")


if __name__ == "__main__":
    sys.exit(main())
