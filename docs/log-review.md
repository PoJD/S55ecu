# Reading a log

Raw logs are in [`logs/`](../logs), public by the owner's decision of 2027-01-02. So a session
reads old logs without a BM3 sign-in. Only a new log needs one, once.

```sh
.venv/bin/python tools/bm3.py logs --out DIR   # from BM3, outside the repository
python3 tools/log_store.py DIR                 # checked, then copied to logs/
```

A log shorter than BM3 lists stays in DIR as `.short` and is asked for again. `log_store.py` stops at
a column it does not know. Look at it, then add it to `KNOWN`.

The file name holds the time in UTC. The header ends with the map's name and a mark for the map,
in place of its BM3 ID. Other cars' logs are in folders named as in `cars/`. Everything else is as exported. Note its revision, slot, fuel, hardware and drive mode.
An upload date alone identifies none of them.

```sh
python3 tools/bm3_headers.py LOG.csv        # which channels it has
python3 tools/bm3_log.py *.csv --bands 3    # every pull, and the average curve in third
python3 tools/bm3_calm.py LOG.csv           # calm driving: jerks, ignition steps, fuel
```

A pull is at least 1.5 s at full pedal in one gear. A **drop** is one cylinder's ignition
angle falling 1.5 degrees or more against the median of all six within about 0.1 s. Knock
control acts on single cylinders, so this points to it without proving it. Logs at 20 rows a
second miss short events. The tool prints what was not logged and gaps between rows. **It never
clears the car for full load**: rail pressure, lambda, trims and temperatures are read by hand. Compare counts only between pulls in the same gear and speed range.

`bm3_calm.py` counts ignition steps and **surges**, short waves of engine speed in one gear with the
clutch closed. They show where a jerk was likely. Compare them with what the driver felt. The
same rules apply to every map, so counts from the same road can be compared.

| Question | Channels | Common mistake |
|---|---|---|
| Torque | Pedal, gear, rpm, clutch torque target and actual | Reading a modelled torque as measured |
| Ignition | Individual corrections, rpm, load | Reading an ignition angle as a correction |
| Fuel | Lambda target and actual by bank, trims, rail pressure | Averaging the banks first |
| Boost | Target and actual, ambient, wastegate, throttle | Mixing gauge and absolute pressure |

Compare an event with a similar calm interval. Separate shifts and pedal changes. A
correction alone does not prove knock, and a clean log does not rule it out elsewhere. Power
in kW is torque in Nm times rpm over 9,549, both at the same moment. State what the log
shows, what is missing and what else could explain it.

## What a calm drive must show

Ten minutes, warm engine, half throttle at most. These are the project's own limits, not BMW's or PTF's. **What is not
logged has not passed.**

1. The log is whole: no gaps, plausible values, and with a switchable map the slot is in it.
2. No warning light and no knock flag.
3. No cylinder whose ignition keeps being corrected.
4. Fuel trims within about 10 % in both banks.
5. Lambda of each bank follows its target and the other bank.
6. Rail pressure follows its target.

`bm3_calm.py` prints 4 to 6 for steady driving and names what is missing. Look at the rows as well, since a mean can
hide a swing. Passing does not prove that the car is healthy. It is the least that is needed to go on.

## What ends the pulls

- One cylinder is corrected again at the same engine speed, a correction grows from pull to pull, or the knock flag is set.
- Lambda is leaner than its target, or the banks part.
- Rail pressure falls away from its target.
- Boost stays behind its target while the wastegate duty is higher than before.
- Torque above the map's curve, or a channel that is missing.
- Anything you see, hear or smell: see [the quick start](quick-start.md#if-something-is-wrong).

**Torque that follows the curve is not proof of which limit acted.** The value is the engine computer's own estimate. Read
*Torque Limit Active* and *Load (Limit)* beside it, and compare slots with different curves.
