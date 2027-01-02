<!-- For a new car read docs/another-car.md. No VIN, e-mail, map IDs, links, pulled maps or table contents. -->

## What this changes

## Car

- Model, year, gearbox:
- Engine and exhaust hardware, and what is not standard:
- Fuel (RON):
- Gearbox software, if not BMW's:
- Map before this one:

## Evidence

- Output of `tools/bm3.py car STOCK COPY`:
- Last lines of `plan` and `apply`:
- How far it was driven: not at all / calm / single pulls / long pulls
- Logs, and what each shows (slot, gear, outside temperature):
- What felt different, good or bad:

## Checks

- [ ] `.venv/bin/python -m unittest discover -s tests` passes
- [ ] The profile is still a `candidate`
- [ ] Logs went through `tools/log_store.py`, and I accept that they are public with speed, date and time
- [ ] Nothing private and no table contents are in the files or their history
