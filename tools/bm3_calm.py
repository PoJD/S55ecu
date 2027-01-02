"""Measure calm driving in BM3 CSV logs: ignition steps, surges, fuel trims, lambda, rail pressure.

Local only. Made to compare maps on the same road, with the same rules for each log.

  steps   the six cylinders' median angle moves 6 deg or more between two rows, at 1.5 to 30 % pedal,
          1,000 to 4,500 rpm, at least 1.5 s after a gear change. Torque control does this by design.
  surges  engine speed waves around its own straight line within 0.8 s, in gear, clutch closed and
          no gear change within 1.5 s. The likely places of a jerk. A rough road can cause one too.

The numbers do not say what caused a jerk.
"""
import argparse
import bisect
import csv
from pathlib import Path
from statistics import mean, median
import sys

import bm3_log as log

PHASES = ("first second after a lift", "1 to 3 s after", "steady")


def calm(rows):
    """Yields (index, seconds since the previous row, phase) for the rows that count."""
    lifted = shifted = -99
    for i, row in enumerate(rows):
        if row["pedal"] < 1.5:
            lifted = row["time"]
        if i and row["gear"] != rows[i - 1]["gear"]:
            shifted = row["time"]
        step = row["time"] - rows[i - 1]["time"] if i else 0
        if 0 < step < 0.4 and 1.5 <= row["pedal"] < 30 and row["gear"] >= 1 and 1000 < row["rpm"] < 4500 \
                and row["time"] - shifted > 1.5:
            since = row["time"] - lifted
            yield i, step, PHASES[0 if since < 1 else 1 if since < 3 else 2]


def ignition_steps(rows, size=6):
    """Seconds and steps of each phase."""
    angle = [median(row[f"angle{c}"] for c in log.CYLINDERS) for row in rows]
    result, last = {phase: [0.0, 0] for phase in PHASES}, -9
    for i, seconds, phase in calm(rows):
        result[phase][0] += seconds
        if abs(angle[i] - angle[i - 1]) >= size and rows[i]["time"] - last > 0.5:
            result[phase][1] += 1
            last = rows[i]["time"]
    return result


def surges(rows, width=0.8, least=40):
    """(time, rpm swing, gear, rpm, pedal) of each wave, strongest first, at least 3 s apart."""
    shifts = [b["time"] for a, b in zip(rows, rows[1:]) if a["gear"] != b["gear"]]
    ratios = {}
    for row in rows:
        if row.get("speed", 0) > 5 and row["pedal"] > 3:
            ratios.setdefault(row["gear"], []).append(row["rpm"] / row["speed"])
    ratios = {gear: median(values) for gear, values in ratios.items()}
    found, start = [], 0
    for end, row in enumerate(rows):
        while row["time"] - rows[start]["time"] > width:
            start += 1
        part = rows[max(0, start):end + 1]
        if len(part) < 6 or part[-1]["time"] - part[0]["time"] < width * 0.7 or len({r["gear"] for r in part}) > 1 \
                or not all(r["gear"] >= 1 and r["pedal"] < 30 and 1000 < r["rpm"] < 4500 for r in part):
            continue
        if "speed" in row:  # With the clutch pressed, engine speed leaves the gear's ratio.
            ratio = ratios.get(row["gear"])
            if not ratio or min(r["speed"] for r in part) <= 5 or any(
                    abs(mean(r["rpm"] / r["speed"] for r in side) / ratio - 1) > 0.06
                    for side in (part[:len(part) // 3], part[len(part) // 3:-(len(part) // 3)], part[-(len(part) // 3):])):
                continue
        at = bisect.bisect(shifts, part[0]["time"] - 1.5)
        if at < len(shifts) and shifts[at] < part[-1]["time"] + 1.5:
            continue
        t, n = mean(r["time"] for r in part), mean(r["rpm"] for r in part)
        slope = sum((r["time"] - t) * (r["rpm"] - n) for r in part) / sum((r["time"] - t) ** 2 for r in part)
        rest = [r["rpm"] - n - slope * (r["time"] - t) for r in part]
        if max(rest) - min(rest) >= least:
            middle = part[len(part) // 2]
            found.append((middle["time"], max(rest) - min(rest), middle["gear"], middle["rpm"], middle["pedal"]))
    chosen = []
    for item in sorted(found, key=lambda f: -f[1]):
        if all(abs(item[0] - other[0]) >= 3 for other in chosen):
            chosen.append(item)
    return chosen


def fuel(rows):
    """Steady driving only. Ratios, so that the log's units do not matter."""
    steady, result = [rows[i] for i, _, phase in calm(rows) if phase == PHASES[2]], []
    for bank in (1, 2):
        if steady and f"trim {bank}" in rows[0]:
            values = [row[f"trim {bank}"] for row in steady]
            result.append(f"trim bank {bank} {mean(values):.3f} ({min(values):.2f} to {max(values):.2f})")
        if steady and {f"lambda {bank}", "lambda target"} <= rows[0].keys():
            values = [row[f"lambda {bank}"] / row["lambda target"] - 1 for row in steady if row["lambda target"]]
            if values:
                off = sum(abs(v) > 0.05 for v in values) / len(values)  # A mean alone can hide a swing.
                result.append(f"lambda bank {bank} {mean(values):+.1%} from target, over 5 % off in {off:.0%} of rows")
    if steady and {"rail", "rail target"} <= rows[0].keys():
        values = sorted(row["rail"] / row["rail target"] for row in steady if row["rail target"])
        if values:
            result.append(f"rail {median(values):.0%} of target, lowest 1 % of rows under {values[len(values) // 100]:.0%}")
    return result


def report(rows, count=8):
    lines = [log.timing(rows)]
    for phase, (seconds, steps) in ignition_steps(rows).items():
        lines.append(f"  Ignition steps, {phase}: {steps} in {seconds:.0f} s"
                     + (f", {steps / seconds * 60:.0f} a minute" if seconds >= 10 else ", too short to compare"))
    for text in fuel(rows) or ["fuel: not logged, or no steady driving"]:
        lines.append("  " + text)
    if missing := [name for name in log.WANTED if name not in rows[0]]:
        lines.append("  Not logged: " + ", ".join(missing))
    waves, minutes = surges(rows), (rows[-1]["time"] - rows[0]["time"]) / 60
    lines.append(f"  Surges over 40 rpm: {len(waves)}" + (f", {len(waves) / minutes:.1f} a minute" if minutes >= 1 else ""))
    lines += [f"  Surge at {t:6.1f} s: {swing:3.0f} rpm, gear {gear:.0f}, {rpm:.0f} rpm, pedal {pedal:.0f} %"
              for t, swing, gear, rpm, pedal in sorted(waves[:count])]
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv_files", type=Path, nargs="+")
    failed = 0
    for number, path in enumerate(parser.parse_args(argv).csv_files, 1):
        try:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                rows, skipped = log.read(stream)
            if not rows:
                raise ValueError("No readable rows.")
        except (OSError, ValueError, csv.Error) as error:
            print(f"Log {number}: cannot read it. {error.strerror if isinstance(error, OSError) else error}", file=sys.stderr)
            failed += 1
            continue
        print(f"Log {number}: {len(rows)} rows, {skipped} skipped, {(rows[-1]['time'] - rows[0]['time']) / 60:.1f} min")
        print("\n".join(report(rows)))
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
