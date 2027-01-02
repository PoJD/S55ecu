"""Put the project's maps, unchanged, into your own BM3 account. Asks before every step.

.venv/bin/python tools/quickstart.py

For an F87 M2 Competition with the manual gearbox. Read docs/quick-start.md first. It cannot
flash. The project's own exceptions, monitors and speed limiter off, are left out.
"""
from pathlib import Path
import re
import sys

import bm3
import bm3_plan as planner
import bm3_session as session

ROOT = Path(__file__).resolve().parent.parent
CONFIG, NAME, ACCEPT = ROOT / "maps" / "road-v2.toml", "S55 Road v2 quick start", "I ACCEPT"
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
    config.pop("switched_off", None)
    roles = "\n".join(f"- Map {n}: {slot['role']}" for n, slot in enumerate(config["slot"], 1))
    return {**config, "name": NAME, "version": version,
            "description": f"{config['name']} {version}, unchanged, from the stock map. 100 RON.\n{roles}"}


def work(config, ask):
    """Two plans: make the copy, then fill it. Each needs its own typed ID."""
    for _ in range(2):
        plan, now = bm3.build(config)
        print("\n" + planner.report(plan, now, config.get("switched_off")))
        if not plan["writes"]:
            return True
        if ask("\nRead the plan. To carry it out, type its ID. Enter stops: ").strip() != plan["plan_id"]:
            print("Stopped. Nothing of this plan was written.")
            return False
        session.request({"op": "approve", "plan": plan})
        problems = bm3.create(config, plan) if now is None else bm3.change(config, plan, now)
        if problems:
            print("READBACK DOES NOT MATCH. Do not flash this map.\n  " + "\n  ".join(problems[:20]))
            return False
        print("Done and read back.")
    return True


def main(ask=input, person=None):
    if not (sys.stdin.isatty() if person is None else person):
        print("A person has to read and answer this, in a terminal.", file=sys.stderr)
        return 2
    opened = False
    try:
        config = quick_config()
        print(DISCLAIMER + f"\nState of this project: {config['car']['evidence']}\n")
        if ask("> ").strip() != ACCEPT:
            print("Stopped. Nothing was done.")
            return 2
        if config["car"]["status"] == "candidate":
            raise planner.PlanError("This car's profile is not confirmed. See docs/another-car.md.")
        print("\nWhat the maps permit:\n" + "\n".join(planner.curve_table(config, [*range(2500, 7500, 500)])))
        session.start(ask("\nPaste the sign-in link from BM3's e-mail. Copy it there, do not open it: "))
        opened = True
        done = work(config, ask)
        if done:
            print(f'\n"{NAME}" is in your account. It is NOT in the car. Go on with step 3 in docs/quick-start.md.')
        return 0 if done else 1
    except (session.SessionError, planner.PlanError, OSError) as error:
        print(session.redact(error), file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.")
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
