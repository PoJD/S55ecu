"""Offline inventory of selected BM3 CSV headers. Never output user fields."""
import argparse
import csv
from collections import Counter
import json
from pathlib import Path
import re
import sys


def key(field):
    return re.sub(r"[^a-z0-9]", "", field.casefold())


def signals(fields):
    for field in fields:
        name = key(field).removeprefix("ram")
        if name in {"enginespeed", "enginespeedrpm", "enginespeed1min", "rpm"}:
            yield "rpm"
        elif name in {"bootmod3mapslot", "bm3mapslot", "mapslot"}:
            yield "slot"
        elif name in {"gear", "currentgear", "gearactual"}:
            yield "gear"
        elif name in {"accelpedal", "acceleratorpedalposition", "pedal"}:
            yield "pedal"
        elif name in {"ignitiontimingcorrtotal", "ignitiontimingcorrtotaldeg"}:
            yield "correction_total"
        elif match := re.fullmatch(
            r"ignitiontimingcorr(?:ection)?cyl(?:inder)?([1-6])(?:deg)?", name
        ):
            yield "correction_" + match[1]
        elif match := re.fullmatch(r"torqueatclutch(actual|target)(?:nm|lbft)?", name):
            yield "torque_" + match[1]


def inventory(stream):
    for _ in range(50):
        line = stream.readline(65537)
        if not line or len(line) > 65536:
            break
        for sep in (",", ";", "\t"):
            try:
                fields = next(csv.reader([line], delimiter=sep, strict=True))
            except (csv.Error, StopIteration):
                continue
            if len(fields) < 2 or key(fields[0]) not in {"time", "times", "timesec", "timems"}:
                continue
            counts = Counter(signals(fields[1:]))
            if counts["rpm"]:
                return {
                    "header_only": True,
                    "columns": len(fields),
                    "recognized_counts": dict(counts),
                    "unrecognized_cylinders": [
                        i for i in range(1, 7) if not counts[f"correction_{i}"]
                    ],
                }
    raise ValueError("Unrecognized header")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args()
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            result = inventory(stream)
    except (OSError, ValueError, csv.Error):
        print("CSV nelze přečíst nebo rozpoznat hlavičku.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
