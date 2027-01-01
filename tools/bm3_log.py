"""Summarize full-throttle pulls in a BM3 CSV by gear and engine speed.

Local only. Prints averages, never raw samples. It cannot tell the map slot
unless the log has that channel, and it does not judge knock or safety.
"""
import argparse
import csv
from pathlib import Path
import re
import sys

COLUMNS = {"time": "time", "pedal": "accelpedal", "rpm": "enginespeed", "gear": "gear",
           "load": "loadactrel", "load_target": "loadtargetrel", "map_psi": "map"}


def key(name):
    return re.sub(r"[^a-z0-9]", "", name.split("[")[0].casefold())


def read(stream):
    """Rows as numbers. A row with a missing value is skipped and counted."""
    reader = csv.reader(stream)
    header = [key(name) for name in next(reader, [])]
    places = {}
    for label, name in COLUMNS.items():
        if header.count(name) != 1:
            raise ValueError(f"Expected one {label} column.")
        places[label] = header.index(name)
    rows, skipped = [], 0
    for line in reader:
        try:
            rows.append({label: float(line[i]) for label, i in places.items()})
        except (ValueError, IndexError):
            skipped += 1
    return rows, skipped


def pulls(rows, gear, step=500, pedal=95):
    """Average each band of engine speed. Seconds is time spent in the band."""
    bands = {}
    for row, following in zip(rows, rows[1:]):
        if row["pedal"] > pedal and round(row["gear"]) == gear:
            band = bands.setdefault(int(row["rpm"] // step * step), {"seconds": 0, "rows": []})
            band["seconds"] += min(max(following["time"] - row["time"], 0), 0.5)
            band["rows"].append(row)
    return [{"rpm": rpm, "seconds": round(band["seconds"], 2), **{
        label: round(sum(r[label] for r in band["rows"]) / len(band["rows"]), 1)
        for label in ("load", "load_target", "map_psi")}} for rpm, band in sorted(bands.items())]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--gear", type=int, default=3, choices=range(1, 7))
    args = parser.parse_args(argv)
    try:
        with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
            rows, skipped = read(stream)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Cannot read this log: {error}", file=sys.stderr)
        return 2
    print(f"gear {args.gear}, pedal above 95 %, {len(rows)} rows, {skipped} skipped")
    print("  rpm  seconds   load  target  MAP psi")
    for band in pulls(rows, args.gear):
        print("{rpm:5} {seconds:8} {load:6} {load_target:7} {map_psi:8}".format(**band))
    return 0


if __name__ == "__main__":
    sys.exit(main())
