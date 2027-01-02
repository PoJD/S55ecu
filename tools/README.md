# Tools

`./tools/setup_cloud.sh` prepares `.venv` and runs all tests. Python 3.12 or later. The log
tools need no packages.

| File | Role |
|---|---|
| `bm3.py` | The command line: login, status, pull, logs, compare, plan, table, car, channels, apply, logout |
| `bm3_channels.py` | Which log channels to select, within BM3's size limits. No network |
| `bm3_plan.py` | Config to exact table values, plan ID, verification. No network |
| `bm3_session.py` | The signed-in browser and the gate for its requests |
| `bm3_headers.py`, `bm3_log.py` | Channels in a log. Pulls, and ignition retard in them |
| `bm3_calm.py` | Calm driving: jerks, ignition steps, trims, lambda and rail pressure |
| `quickstart.py` | For others: our maps into their account, with a disclaimer and a typed ID for each plan |
| `map_charts.py` | Pictures and tables in `docs/maps-vs-stock.md`, from a map's config |
| `log_store.py` | Checks downloaded logs for private data and copies them to `logs/` |

## The gate

BM3 has no public API, so the tools use its web app in a headless Chromium. Every request
passes one gate.

- Reads are an explicit list. GETs are included, since some BM3 GETs change data.
- Five writes exist: convert to CustomROM, rename, which also sets version and description,
  save tables, save settings, save log channels. Each passes
  once, in order, and only if it equals the next request of the plan whose ID was given.
- Flashing, export, transfer, purchase and deletion are in no list.

Refused requests appear in `status`. After a BM3 update, look there first. Requests that
follow a redirect do not pass the gate again. This is a limit of Playwright. One that leaves
the lists is noticed afterwards, and the session then refuses every write. The sign-in hosts
stay reachable for the whole session, since the web app renews its sign-in there.

The session checks that a plan matches its ID. It trusts local programs of the same user to hand
over only a plan the owner approved. No code here can check that.

## The plan

A config names each slot's role and, if wanted, a `torque` curve with each gear's share of
it, and `reduction_pct` for BM3's own Torque By Gear. It also names its car. A profile in `cars/`
says which stock map that car has and which table holds its gearbox's limit. BM3 must report the
same engine, gearbox, chassis and ROM for the stock map, and for the copy the same car with the ROM name that the
conversion gives. The opened tables must be of those ROMs, and their rpm limit the profile's. The stock map is opened and checked before
the conversion, and the copy before it gets its name. A gearbox name outside the list in `bm3_plan.py` stops every live plan. `apply` refuses a `candidate`, a profile nobody has
confirmed, without `--unproven`. The planner

1. accepts only a complete CustomROM copy of this car's map, with all 28 tables in every slot,
   whose shared tables, axes, units and scales equal the stock map, except for what BM3's
   conversion is known to change,
2. gives every slot slot 1's stock tables, on the slot's own axes,
3. writes the torque curves into both gear limit tables. It refuses more than 550 Nm, where
   BMW's torque monitoring would need changing, and more than 350 kW. This holds for the stored
   values in every gear and slot, also between the points, up to the 7,450 rpm limiter. Half a
   kilowatt is tolerated, since a straight torque line bulges in power,
4. raises the gearbox's shared torque limit, here the 6MT one, to the highest curve, never below stock,
5. with `pedal = "sport"`, copies the Sport pedal curve to the other drive modes,
6. with `display`, sets the sport display's full scale in every slot,
7. with `burble`, sets BM3's CUSTOM burbles in every slot. BM3 applies them at download, so the tables do not show them,
8. sets the number of active slots, turns AntiLag off, sets Torque By Gear, and switches
   off only what `switched_off` names. It never switches anything back on, but lists all that is off.

A slot without a curve has 550 Nm in every gear under the raised shared limit. It is not
stock.

It never moves an axis and never touches a map that is locked, export-blocked or tied to a
tuner other than the owner's own profile, which BM3 stamps on every save. `plan` lists where a
slot's own axes cannot hold the stock surface, and stops at a table the profile does not name for that. It also
shows the description it would replace. The ID covers the car, map, revision and every
request. `apply` compares everything read back, with a checksum for the tables BM3 does not let
anyone edit.

`table maps/road-v2.toml` shows a config in Nm and kW from the file alone. `car STOCK.json COPY.json`
drafts a profile for another car. Preview a plan without an account, from pulled files:

```sh
python3 tools/bm3.py plan maps/road-v2.toml --copy /private/copy.json --stock /private/stock.json
```

`tools/bm3.py compare A.json B.json` counts the differences of two pulled maps and names the
tables, without values. That includes those BM3 does not let anyone edit.

Exit codes: 0 done, 1 the result differs from the plan, 2 refused or failed.
