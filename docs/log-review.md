# Reading a log

Keep the CSV outside the repository. Note its revision, slot, fuel, hardware and drive mode.
An upload date alone identifies none of them.

```sh
python3 tools/bm3_headers.py LOG.csv        # which channels it has
python3 tools/bm3_log.py LOG.csv --gear 3   # full-throttle averages by engine speed
```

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
