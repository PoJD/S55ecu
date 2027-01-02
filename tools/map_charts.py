"""Draw how a map differs from the stock car, and keep docs/maps-vs-stock.md current.

python3 tools/map_charts.py                      the project's map, into docs/
python3 tools/map_charts.py CONFIG --out DIR     pictures of your own config

Run it after every change to a map. A test fails while the page is out of date. Stock is
what BMW publishes for the car, from its file in cars/, not a table from BMW's software.
"""
import argparse
from html import escape
from pathlib import Path
import re
import sys

import bm3_plan as planner

ROOT = Path(__file__).resolve().parent.parent
CONFIG, PAGE = ROOT / "maps" / "road-v2.toml", ROOT / "docs" / "maps-vs-stock.md"
RPM = range(2500, 7001, 100)
COLUMNS = (2500, 3000, 4000, 5000, 6000, 7000)
BLUE, STOCK = "#257de0", "#8a8a8a"
SHADES = ("#84b9f3", "#338ced", "#1b64be", "#0e3d7e")  # First gear lightest. One hue, validated as ordinal.
INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"
WIDTH, LEFT, RIGHT, PANEL, TOP = 720, 74, 20, 300, 112


def stock_nm(car, rpm):
    """BMW's flat torque up to its end, then BMW's constant power."""
    return min(car["bmw_nm"], car["bmw_kw"] * 9549.3 / rpm)


def curve(slot, gear):
    return lambda rpm: planner.torque(slot["torque"], gear, rpm)


def kilowatt(nm):
    return lambda rpm: nm(rpm) * rpm / 9549.3


def gear_groups(slot, gears):
    """[(label, a gear of the group)], gears with the same share together, lowest first."""
    groups = {}
    for gear in range(1, gears + 1):
        groups.setdefault(slot["torque"].get(f"gear{gear}", 1), []).append(gear)
    return [(f"gear {g[0]}" if len(g) == 1 else f"gears {g[0]} to {g[-1]}", g[0]) for g in groups.values()]


def text(x, y, words, size=20, fill=INK, more=""):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" {more}>{escape(words)}</text>'


def key(x, y, colour, words, dash=""):
    return [f'<line x1="{x}" y1="{y - 7}" x2="{x + 34}" y2="{y - 7}" stroke="{colour}" stroke-width="4" {dash}/>', text(x + 42, y, words, 20, SOFT)]


def picture(title, note, panels, low, high, step, unit):
    """One panel per map under each other, so that a phone can show it. panels: [(name, [(words, colour, f)])]"""
    height = TOP + PANEL * len(panels)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" '
           f'font-family="system-ui, sans-serif" role="img" aria-label="{escape(title)}">',
           f'<rect width="{WIDTH}" height="{height}" fill="#ffffff"/>', text(20, 38, title, 27, INK, 'font-weight="600"'), text(20, 68, note, 19, SOFT)]
    for index, (name, lines) in enumerate(panels):
        top = TOP + PANEL * index
        upper, lower = top + 46, top + PANEL - 44

        def px(rpm):
            return LEFT + (rpm - RPM[0]) * (WIDTH - LEFT - RIGHT) / (RPM[-1] - RPM[0])

        def py(value):
            return lower - (value - low) * (lower - upper) / (high - low)

        out.append(text(20, top + 22, name, 22, INK, 'font-weight="600"'))
        x = WIDTH - RIGHT - sum(62 + 10.5 * len(words) for words, *_ in lines) + 20
        for words, colour, _ in lines:
            out += key(round(x), top + 22, colour, words)
            x += 62 + 10.5 * len(words)
        for value in range(low, high + 1, step):
            out.append(f'<line x1="{LEFT}" y1="{py(value):.1f}" x2="{WIDTH - RIGHT}" y2="{py(value):.1f}" stroke="{GRID}"/>')
            out.append(text(LEFT - 10, py(value) + 6, f"{value}", 18, SOFT, 'text-anchor="end"'))
        for rpm in range(3000, 7001, 1000):
            out.append(text(px(rpm), lower + 26, f"{rpm:,}" + (" rpm" if rpm == 7000 else ""), 18, SOFT,
                            f'text-anchor="{"end" if rpm == 7000 else "middle"}"'))
        out.append(text(LEFT + 6, upper - 4, unit, 18, SOFT))
        for _, colour, f in lines:
            points = " ".join(f"{px(rpm):.1f},{py(f(rpm)):.1f}" for rpm in RPM)
            out.append(f'<polyline points="{points}" fill="none" stroke="{colour}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>')
    return "\n".join([*out, "</svg>", ""])


def pictures(config):
    """{file name: SVG} for a config. Slots without a curve have nothing to draw."""
    car = config["car"]
    slots = [(f"Map {n}: {s['role']}", s) for n, s in enumerate(config["slot"], 1) if "torque" in s]
    planner.need(slots, "No slot has a torque curve.")
    stock = ("stock", STOCK, lambda rpm: stock_nm(car, rpm))
    top = range(1, car["gears"] + 1)[-1]
    gears = []
    for name, slot in slots:
        groups = gear_groups(slot, car["gears"])
        planner.need(len(groups) <= len(SHADES), "At most four different gear shares can be drawn.")
        gears.append((name, [stock, *((words.replace("gears ", "").replace("gear ", "").replace(" to ", "-"), shade, curve(slot, gear))
                                      for (words, gear), shade in zip(groups, [*SHADES[:len(groups) - 1], SHADES[-1]]))]))
    return {
        "torque.svg": picture("Permitted torque at the clutch", "Highest gears. Stock as BMW publishes it. Limits, not dyno results.",
                              [(name, [stock, ("this map", BLUE, curve(slot, top))]) for name, slot in slots], 350, 600, 50, "Nm"),
        "power.svg": picture("The same as power", f"Highest gears. Stock stays level from {car['bmw_kw_rpm'][0]:,} rpm.",
                             [(name, [("stock", STOCK, kilowatt(stock[2])), ("this map", BLUE, kilowatt(curve(slot, top)))]) for name, slot in slots],
                             100, 400, 50, "kW"),
        "gears.svg": picture("Permitted torque by gear", "The numbers in each legend are gears. Stock is the same in every gear.", gears, 250, 600, 50, "Nm")}


def tables(config):
    """The same figures as text, for the page."""
    car, lines = config["car"], []
    head = "| Map | " + " | ".join(f"{rpm:,}" for rpm in COLUMNS) + " rpm | Top |"
    rule = "|---|" + "---:|" * (len(COLUMNS) + 1)
    lines += ["Permitted Nm in the highest gears, and the difference from stock:", "", head, rule,
              "| Stock, published | " + " | ".join(f"{stock_nm(car, rpm):.0f}" for rpm in COLUMNS) + f" | {car['bmw_kw']} kW |"]
    for number, slot in enumerate(config["slot"], 1):
        if "torque" not in slot:
            continue
        nm = curve(slot, car["gears"])
        power, rpm = planner.peak_power(list(RPM), [nm(x) for x in RPM])
        cells = [f"{nm(x):.0f} ({nm(x) - stock_nm(car, x):+.0f})" for x in COLUMNS]
        lines.append(f"| {number} {slot['role']} | " + " | ".join(cells) + f" | {power:.0f} kW at {round(rpm, -1):,.0f} |")
    lines += ["", "Share of that torque in the lower gears:", "", "| Map | " + " | ".join(f"Gear {g}" for g in (1, 2, 3, 4)) + " |", "|---|---:|---:|---:|---:|"]
    lines += [f"| {n} {s['role']} | " + " | ".join(f"{s['torque'].get(f'gear{g}', 1):.0%}" for g in (1, 2, 3, 4)) + " |"
              for n, s in enumerate(config["slot"], 1) if "torque" in s]
    return "\n".join(lines)


def fill(page, config, version, folder):
    """Replace the generated part of the page."""
    images = "\n\n".join(f"![{alt}]({folder}/{name})" for name, alt in (
        ("torque.svg", "Torque of each map against stock"), ("power.svg", "Power of each map against stock"), ("gears.svg", "Torque of each map by gear")))
    body = f"<!-- generated: tools/map_charts.py -->\n\n**{config['name']} {version}**\n\n{images}\n\n{tables(config)}\n\n<!-- end -->"
    new, count = re.subn(r"<!-- generated.*<!-- end -->", lambda _: body, page, flags=re.S)
    planner.need(count == 1, "The page has no generated part.")
    return new


def project_files():
    """{path: text} of everything the project's own map needs."""
    config = planner.load_config(CONFIG.read_text(encoding="utf-8"))
    note = planner.map_note(config, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
    folder = PAGE.parent / "images"
    return {**{folder / name: svg for name, svg in pictures(config).items()},
            PAGE: fill(PAGE.read_text(encoding="utf-8"), config, note["version"], "images")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("config", type=Path, nargs="?")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if bool(args.config) != bool(args.out):
        parser.error("CONFIG and --out go together")
    try:
        files = {args.out / name: svg for name, svg in pictures(planner.load_config(args.config.read_text(encoding="utf-8"))).items()} \
            if args.config else project_files()
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            print(path)
    except (planner.PlanError, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
