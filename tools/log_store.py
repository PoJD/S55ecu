"""Put downloaded BM3 logs into logs/, which is public.

python3 tools/log_store.py DIR          the project's own car
python3 tools/log_store.py DIR CAR      another car, into logs/CAR/. CAR is its file in cars/

Copies what logs/ does not have yet, as BM3 exported it. One thing is replaced: BM3's ID of
the map at the end of the header becomes a short mark, the same for the same map.

A log passes only if it has nothing but known columns, numbers, and a plain map name without
anything like an ID. One that does not pass stops the whole batch. A new column has to be
looked at and added to logging/road.toml or KNOWN first.
"""
from pathlib import Path
import csv
import hashlib
import re
import sys
import tomllib

from bm3_channels import key

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "logs"
NAME = re.compile(r"log_\d{4}-\d\d-\d{8}_[0-9a-f]{8}\.csv")
# Seen in the logs of 2020 and 2021, besides those in logging/road.toml.
KNOWN = {"Time", "Ambient Pressure", "Boost Pressure (Deviation)", "Lambda", "Load Target (Rel.)", "Relative Air Filling"}
UNIT = re.compile(r"\[[\w/%\u00b0.]{0,8}\]$")
MAP_NAME = re.compile(r"bootmod3_[\d.]{1,12}_[A-Za-z0-9 .+-]{1,60}")
MAP_ID = re.compile(r"[0-9a-fA-F]{24}")
MARK = re.compile(r"map-[0-9a-f]{8}")
LOOKS_LIKE_ID = re.compile(r"(?=[a-z0-9]*\d)[a-z0-9]{12,}", re.I)


def known_columns():
    wishes = tomllib.loads((ROOT / "logging" / "road.toml").read_text(encoding="utf-8"))
    return {key(name) for name in (*KNOWN, *(n for names in wishes.values() for n in names))}


def public(text):
    """The log as it may be published, or ValueError."""
    header, end, rest = text.partition("\n")
    line = header.rstrip("\r")
    *columns, name, last = next(csv.reader([line]), []) if line.count(",") > 1 else ["", "", ""]
    unknown = [c for c in columns if key(UNIT.sub("", c)) not in known_columns()]
    if unknown:
        raise ValueError(f"{len(unknown)} unknown columns, the first is {ascii(unknown[0][:40])}. Nothing was stored.")
    if not MAP_NAME.fullmatch(name) or LOOKS_LIKE_ID.search(name.split("_", 2)[2]):
        raise ValueError("The map's name is not plain. Nothing was stored.")
    if MAP_ID.fullmatch(last):
        header = header.replace(last, "map-" + hashlib.sha256(last.encode()).hexdigest()[:8])
    elif not MARK.fullmatch(last):
        raise ValueError("The header does not end with a map ID. Nothing was stored.")
    if re.search(r"[^-0-9.,\r\n]", rest):
        raise ValueError("A row holds more than numbers. Nothing was stored.")
    return header + end + rest


def store(folder, target=LOGS):
    ready = {}
    for path in sorted(folder.glob("log_*.csv")):
        if not NAME.fullmatch(path.name):
            raise ValueError("Expected the names that tools/bm3.py logs gives.")
        if not (target / path.name).exists():
            ready[path.name] = public(path.read_bytes().decode("utf-8"))
    target.mkdir(parents=True, exist_ok=True)
    for name, text in ready.items():
        (target / name).write_bytes(text.encode("utf-8"))
    return len(ready)


if __name__ == "__main__":
    try:
        target = LOGS / sys.argv[2] if len(sys.argv) > 2 else LOGS
        if len(sys.argv) > 2 and sys.argv[2] not in {p.stem for p in (ROOT / "cars").glob("*.toml")}:
            raise ValueError("There is no such file in cars/.")
        print(f"{store(Path(sys.argv[1]), target)} new logs in {target.relative_to(ROOT)}/.")
    except (IndexError, OSError, ValueError) as error:
        sys.exit(__doc__ if isinstance(error, IndexError) else str(error))
