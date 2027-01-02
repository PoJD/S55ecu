"""Find full-throttle pulls in BM3 CSV logs and look for ignition retard.

Local only. Prints results, never raw samples or file names.

Two signs of knock control are reported for each pull:
  drops   one cylinder's ignition angle falls 1.5 deg or more against the median of
          all six within about 0.1 s. An indirect sign, for logs without corrections.
  corr    the lowest individual correction, where the log has those channels.
Neither proves knock. Both say where to look and allow pulls to be compared. This summary
never clears a car for full load. It does not judge fuel, lambda or temperatures.
"""
import argparse
import csv
from pathlib import Path
import re
from statistics import mean, median
import sys

CYLINDERS = range(1, 7)
NAMES = {"time": "time", "accelpedal": "pedal", "enginespeed": "rpm", "gear": "gear",
         "loadactrel": "load", "map": "map", "mafhfm": "air", "iat": "iat",
         "knockdetected": "knock", "vehiclespeed": "speed", "bootmod3mapslot": "slot", "mapslot": "slot",
         "hpfpact": "rail", "hpfptarget": "rail target", "lambdaactbank1": "lambda 1", "lambdaactbank2": "lambda 2",
         "lambdatarget": "lambda target", "stftbank1ctrlfactword": "trim 1", "stftbank2integ": "trim 2",
         "torqueatclutchactual": "torque", "torqueatclutchtarget": "torque target", "torquelimitactiveflag": "limit",
         **{f"ignitiontiming{c}": f"angle{c}" for c in CYLINDERS},
         **{f"ignitiontimingcorrcyl{c}": f"corr{c}" for c in CYLINDERS}}
NEEDED = {"time", "pedal", "rpm", "gear", *(f"angle{c}" for c in CYLINDERS)}
# Without these a log cannot answer the questions of docs/plan.md, so their absence is printed.
WANTED = ("slot", "knock", *(f"corr{c}" for c in CYLINDERS), "map", "iat", "rail", "rail target", "lambda 1",
          "lambda 2", "lambda target", "trim 1", "trim 2", "torque", "torque target", "limit")
TO_BAR = {"hpa": lambda v: v / 1000, "psia": lambda v: v * 0.0689476,
          "psig": lambda v: v * 0.0689476 + 1.013}
UNITS = {"map": TO_BAR, "air": {"kg/h": float, "lb/min": lambda v: v * 27.2155},
         "iat": {"c": float, "f": lambda v: (v - 32) / 1.8}}


def column(title):
    """Our name for a BM3 column, and how to convert its unit."""
    match = re.fullmatch(r"(?:\((?:RAM|BM3)\)\s*)?(.*?)\s*(?:\[(.*)\])?", title.strip(), re.DOTALL)
    name = NAMES.get(re.sub(r"[^a-z0-9]", "", match[1].casefold()))
    if name in UNITS:
        unit = (match[2] or "").casefold().strip("° ")
        return (name, UNITS[name][unit]) if unit in UNITS[name] else (None, None)
    return name, float


def read(stream):
    """Rows of known channels. Returns the number of unreadable rows as well."""
    reader = csv.reader(stream)
    places = {}
    for index, title in enumerate(next(reader, [])):
        name, convert = column(title)
        if name and name not in places:  # A RAM twin of a channel adds nothing.
            places[name] = (index, convert)
    if missing := NEEDED - set(places):
        raise ValueError("Missing channels: " + ", ".join(sorted(missing)))
    rows, skipped = [], 0
    for line in reader:
        try:
            rows.append({name: convert(float(line[i])) for name, (i, convert) in places.items()})
        except (ValueError, IndexError):
            skipped += 1
    return rows, skipped


def timing(rows, limit=0.15):
    """Typical step, and every longer one. Short events in a gap are lost, in calm driving as well."""
    steps = [(b["time"] - a["time"], a["time"]) for a, b in zip(rows, rows[1:])]
    if not steps:
        return "  Timing: too few rows"
    gaps = [step for step in steps if not 0 < step[0] <= limit]
    text = f"  Timing: {median(s[0] for s in steps):.3f} s a row"
    if gaps:
        worst = max(gaps, key=lambda g: abs(g[0]))
        text += f", {len(gaps)} gaps, worst {worst[0]:.2f} s at {worst[1]:.1f} s"
    return text


def find_pulls(rows, pedal=90, seconds=1.5, gain=500):
    """Stretches in one gear and one map slot at full pedal that last and gain engine speed."""
    found, current = [], []
    for row in [*rows, None]:
        on = row is not None and row["pedal"] > pedal and row["gear"] >= 1
        if on and current and row["gear"] == current[-1]["gear"] \
                and row.get("slot") == current[-1].get("slot") and 0 <= row["time"] - current[-1]["time"] < 0.6:
            current.append(row)
            continue
        if current and current[-1]["time"] - current[0]["time"] >= seconds \
                and current[-1]["rpm"] - current[0]["rpm"] >= gain:
            found.append(current)
        current = [row] if on else []
    return found


def drops(pull, size=1.5, window=0.12, rest=0.4):
    """When one cylinder falls behind the others. (cylinder, rpm, degrees) each."""
    gaps = [[row[f"angle{c}"] - median(row[f"angle{k}"] for k in CYLINDERS) for c in CYLINDERS] for row in pull]
    events = []
    for c in CYLINDERS:
        quiet = pull[0]["time"] + 0.3  # The step onto the pedal moves every angle.
        for i, row in enumerate(pull):
            if row["time"] < quiet:
                continue
            recent = [gaps[k][c - 1] for k in range(max(0, i - 5), i) if row["time"] - pull[k]["time"] <= window]
            fall = max(recent, default=gaps[i][c - 1]) - gaps[i][c - 1]
            if fall >= size:
                events.append((c, row["rpm"], fall))
                quiet = row["time"] + rest
    return sorted(events, key=lambda e: e[1])


def summary(pull):
    events = drops(pull)
    result = {"gear": round(pull[0]["gear"]), "from": pull[0]["rpm"], "to": pull[-1]["rpm"],
              "seconds": pull[-1]["time"] - pull[0]["time"], "events": events,
              "gap": max(b["time"] - a["time"] for a, b in zip(pull, pull[1:])),
              "knock": sum(bool(row["knock"]) for row in pull) if "knock" in pull[0] else None}
    for name in ("map", "air"):
        if name in pull[0]:
            result[name] = max(row[name] for row in pull)
    if "iat" in pull[0]:
        result["iat"] = (pull[0]["iat"], pull[-1]["iat"])
    if "slot" in pull[0]:
        result["slot"] = pull[0]["slot"]  # find_pulls ends a pull where the slot changes.
    if corrected := [c for c in CYLINDERS if f"corr{c}" in pull[0]]:
        result["corr"] = {c: min(row[f"corr{c}"] for row in pull) for c in corrected}
    return result


def line(s):
    text = f"gear {s['gear']}  {s['from']:5.0f}-{s['to']:<5.0f} {s['seconds']:4.1f} s"
    if "slot" in s:
        text = f"slot {s['slot']:g}  " + text
    if "map" in s:
        text += f"  MAP {s['map']:.2f} bar"
    if "air" in s:
        text += f"  air {s['air']:4.0f} kg/h"
    if "iat" in s:
        text += f"  IAT {s['iat'][0]:.0f}->{s['iat'][1]:.0f} C"
    text += f"  drops {len(s['events'])}"
    if s["events"]:
        worst = max(s["events"], key=lambda e: e[2])
        text += f", worst {worst[2]:.1f} deg cyl {worst[0]} at {worst[1]:.0f}"
    if "corr" in s:
        text += "  corr " + " ".join(f"{s['corr'][c]:.1f}" if c in s["corr"] else "-" for c in CYLINDERS)
    if s["gap"] > 0.15:  # Shorter events than this fall between two rows.
        text += f"  GAP {s['gap']:.2f} s"
    if s["knock"] is None:
        return text + "  knock flag not logged"
    return text + (f"  KNOCK FLAG {s['knock']}" if s["knock"] else "")


def bands(pulls, gear, step=500):
    """Averages by engine speed, for the shape of a curve."""
    groups = {}
    for pull in pulls:
        for row in pull:
            if round(row["gear"]) == gear:
                groups.setdefault(int(row["rpm"] // step * step), []).append(row)
    return [(rpm, {n: mean(r[n] for r in rows) for n in ("load", "map", "air") if all(n in r for r in rows)})
            for rpm, rows in sorted(groups.items())]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv_files", type=Path, nargs="+")
    parser.add_argument("--bands", type=int, choices=range(1, 7), metavar="GEAR", help="average by engine speed")
    args = parser.parse_args(argv)
    everything, failed = [], 0
    for number, path in enumerate(args.csv_files, 1):
        try:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                rows, skipped = read(stream)
        except (OSError, ValueError, csv.Error) as error:
            reason = error.strerror if isinstance(error, OSError) else error
            print(f"Log {number}: cannot read it. {reason}", file=sys.stderr)
            failed += 1
            continue
        pulls = find_pulls(rows)
        everything += pulls
        print(f"Log {number}: {len(rows)} rows, {skipped} skipped, {len(pulls)} pulls"
              + ("" if pulls else ". Nothing here says anything about full load"))
        print(timing(rows))
        if missing := [name for name in WANTED if rows and name not in rows[0]]:
            print("  Not logged: " + ", ".join(missing))
        for pull in pulls:
            print("  " + line(summary(pull)))
    seconds = sum(p[-1]["time"] - p[0]["time"] for p in everything)
    if seconds:
        events = [e for p in everything for e in drops(p)]
        print(f"All: {len(everything)} pulls, {seconds:.0f} s, {len(events) / seconds * 10:.1f} drops in 10 s, by cylinder "
              + " / ".join(str(sum(e[0] == c for e in events)) for c in CYLINDERS))
    if args.bands:
        for rpm, values in bands(everything, args.bands):
            print(f"  {rpm:5} " + "  ".join(f"{k} {v:.4g}" for k, v in values.items()))
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
