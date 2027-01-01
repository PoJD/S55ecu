# Tools

`./tools/setup_cloud.sh` prepares `.venv` and runs all tests. Python 3.12 or later. The log
tools need no packages.

| File | Role |
|---|---|
| `bm3.py` | The command line: login, status, pull, plan, apply, logout |
| `bm3_plan.py` | Config to exact table values, plan ID, verification. No network |
| `bm3_session.py` | The signed-in browser and the gate for its requests |
| `bm3_headers.py`, `bm3_log.py` | Channels in a log, full-throttle averages |

## The gate

BM3 has no public API, so the tools use its web app in a headless Chromium. Every request
passes one gate.

- Reads are an explicit list. GETs are included, since some BM3 GETs change data.
- Four writes exist: convert to CustomROM, rename, save tables, save settings. Each passes
  once, and only if it equals the request armed for the approved plan.
- Flashing, export, transfer, purchase and deletion are in no list.

Refused requests appear in `status`. After a BM3 update, look there first. Requests that
follow a redirect do not pass the gate again. This is a limit of Playwright.

## The plan

A config names each slot's role and, if wanted, `torque_nm` by gear and `reduction_pct` by
gear. The planner

1. accepts only a CustomROM copy whose shared tables equal the stock map,
2. gives every slot slot 1's stock tables, on the slot's own axes,
3. writes the torque curves into both gear limit tables, and refuses a value above stock,
4. sets the number of active slots, turns AntiLag off and sets Torque By Gear.

It never moves an axis and never touches a map that is locked, export-blocked or tied to a
tuner. The plan ID covers the map, its revision, its settings and every new value.

Preview without an account, from pulled files:

```sh
python3 tools/bm3.py plan maps/road-v1.toml --copy /private/copy.json --stock /private/stock.json
```

Exit codes: 0 done, 1 the result differs from the plan, 2 refused or failed.
