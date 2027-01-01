"""Inspect BM3 observations and review proposed changes offline. No live actions."""
import argparse
import json
from pathlib import Path
import re
import sys


def login_status(text):
    """Report observed prompts only. Absence of a prompt never proves sign-in."""
    text = " ".join(text.casefold().replace("’", "'").split())
    if "security check didn't pass" in text:
        return "verification_rejected"
    if "complete the check" in text or "verify you are human" in text:
        return "verification_required"
    if "continue with email" in text and "email address" in text:
        return "email_form"
    return "unknown"


def inspect_login(page):
    """Read the rendered body from a synchronous Playwright Page."""
    return login_status(page.locator("body").inner_text(timeout=3000))


FIELDS = {
    "rom": "rom", "bootloader": "bootloader", "software": "software",
    "kalibrace": "calibration", "calibration": "calibration",
}


def details(text):
    """Parse the four copied fields seen in the mobile Technical Details panel."""
    result = {}
    for line in text.splitlines():
        label, sep, value = line.partition(":")
        field = FIELDS.get(label.strip().casefold())
        if not field or not sep:
            continue
        pattern = r"[0-9a-f]{6}" if field == "rom" else r"[0-9a-f]{8}-[0-9]{3}(?:\.[0-9]{3}){2}"
        value = value.strip().lower()
        if field in result or not re.fullmatch(pattern, value):
            raise ValueError("Invalid or duplicate technical field.")
        result[field] = value
    if set(result) != set(FIELDS.values()):
        raise ValueError("Incomplete technical details.")
    return result


def compare(left, right):
    a, b = details(left), details(right)
    return {"metadata_only": True, "fields_match": {k: a[k] == b[k] for k in a}}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key.")
        result[key] = value
    return result


def snapshot(text):
    """Read a project snapshot of confirmed gear-reduction settings only."""
    data = json.loads(text, object_pairs_hook=unique)
    if type(data) is not dict or set(data) != {"map", "revision", "scopes"}:
        raise ValueError("Unexpected snapshot structure.")
    for key in ("map", "revision"):
        if not isinstance(data[key], str) or not re.fullmatch(r"[a-zA-Z0-9._-]{1,64}", data[key]):
            raise ValueError("Expected a local map alias and revision.")
    scopes = data["scopes"]
    if not isinstance(scopes, dict) or not scopes:
        raise ValueError("Missing scope.")
    for scope, gears in scopes.items():
        if scope not in {"shared", "slot1", "slot2", "slot3", "slot4"}:
            raise ValueError("Unexpected scope.")
        if not isinstance(gears, dict) or not gears:
            raise ValueError("Missing gear data.")
        for gear, pct in gears.items():
            if gear not in {"1", "2", "3", "4", "5", "6"} or type(pct) is not int or not 0 <= pct <= 100:
                raise ValueError("Expected a six-speed gear and a whole percentage.")
    return data


def review(before, proposed, observed=None):
    """Compare equivalent fields only. An observation is a fresh readback."""
    base, target = snapshot(before), snapshot(proposed)
    if base["map"] != target["map"] or base["revision"] != target["revision"]:
        raise ValueError("Map or base revision mismatch.")
    old, new = base["scopes"], target["scopes"]
    if old.keys() != new.keys() or any(old[s].keys() != new[s].keys() for s in old):
        raise ValueError("Coverage mismatch.")
    changes = [
        {"scope": s, "gear": int(g), "before_pct": old[s][g], "after_pct": new[s][g]}
        for s in sorted(old) for g in sorted(old[s]) if old[s][g] != new[s][g]
    ]
    report = {"dry_run": True, "changes": changes}
    if observed is not None:
        actual = snapshot(observed)
        if base["map"] != actual["map"]:
            raise ValueError("Readback belongs to another map.")
        report["fields_match"] = actual["scopes"] == new
        report["revision_changed"] = actual["revision"] != base["revision"]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, files in {"status": ["text"], "compare": ["left", "right"],
                        "plan": ["before", "proposal"],
                        "verify": ["before", "proposal", "readback"]}.items():
        sub = commands.add_parser(name)
        for field in files:
            sub.add_argument(field, type=Path)
    args = vars(parser.parse_args())
    command = args.pop("command")
    try:
        inputs = [p.read_text(encoding="utf-8-sig") for p in args.values()]
        if command == "status":
            result = {"observed": login_status(inputs[0])}
        elif command == "compare":
            result = compare(*inputs)
        else:
            result = review(*inputs)
    except (OSError, ValueError, RecursionError):
        print("Cannot review inputs. Check file formats, map, revision and coverage.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    if command == "status":
        return 1  # No state authorizes continuation.
    if command == "verify":
        stale = bool(result["changes"]) and not result["revision_changed"]
        return int(stale or not result["fields_match"])
    if command == "compare":
        return int(not all(result["fields_match"].values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
