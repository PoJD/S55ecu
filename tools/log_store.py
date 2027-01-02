"""Put downloaded BM3 logs into logs/, which is public.

python3 tools/log_store.py DIR

Copies what logs/ does not have yet, as BM3 exported it. One thing is replaced: BM3's ID of
the map at the end of the header becomes a short mark, the same for the same map. Refuses
everything if one file holds a VIN, an e-mail address, a position or a token.
"""
from pathlib import Path
import hashlib
import re
import sys

LOGS = Path(__file__).resolve().parent.parent / "logs"
NAME = re.compile(r"log_\d{4}-\d\d-\d{8}_[0-9a-f]{8}\.csv")
PRIVATE = {"a VIN": re.compile(r"\b(?=[A-Z0-9]*[A-Z])(?=[A-Z0-9]*\d)[A-HJ-NPR-Z0-9]{17}\b"),
           "an e-mail address": re.compile(r"[\w.+-]+@[\w-]+\.\w+"),
           "a position": re.compile(r"latitude|longitude|\bgps\b", re.I),
           "a token": re.compile(r"eyJ[\w-]+\.|auth0\|"),
           "a BM3 ID": re.compile(r"\b[0-9a-f]{24}\b")}


def public(text):
    """The log as it may be published, or ValueError."""
    header, end, rest = text.partition("\n")
    header = re.sub(r"\b[0-9a-f]{24}(?=\s*$)", lambda m: "map-" + hashlib.sha256(m[0].encode()).hexdigest()[:8], header)
    text = header + end + rest
    for what, pattern in PRIVATE.items():
        if pattern.search(text):
            raise ValueError(f"A log contains {what}. Nothing was stored.")
    return text


def store(folder, target=LOGS):
    ready = {}
    for path in sorted(folder.glob("log_*.csv")):
        if not NAME.fullmatch(path.name):
            raise ValueError("Expected the names that tools/bm3.py logs gives.")
        if not (target / path.name).exists():
            ready[path.name] = public(path.read_bytes().decode("utf-8"))
    target.mkdir(exist_ok=True)
    for name, text in ready.items():
        (target / name).write_bytes(text.encode("utf-8"))
    return len(ready)


if __name__ == "__main__":
    try:
        print(f"{store(Path(sys.argv[1]))} new logs in logs/.")
    except (IndexError, OSError, ValueError) as error:
        sys.exit(__doc__ if isinstance(error, IndexError) else str(error))
