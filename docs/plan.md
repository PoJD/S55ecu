# Plan

Status 2027-01-01. Evidence is in the [baseline](baseline.md), documents in the
[sources](sources.md).

## Road v1

[`maps/road-v1.toml`](../maps/road-v1.toml) is a **draft**. It starts from the car's stock
map, so fuel, ignition, boost control and protection in every slot are BMW's. It changes
one thing: the maximum permissible clutch torque by gear and engine speed.

| Slot | Role | Third gear at 3,000 / 4,000 / 5,400 / 7,000 rpm |
|---|---|---|
| 1 | Road | 410 / 440 / 485 / 405 Nm |
| 2 | Low grip | 305 / 330 / 365 / 305 Nm |
| 3 | Stock reference | 550 / 550 / 534 / 412 Nm |

- **Progressive.** Permitted torque rises to about 5,400 rpm instead of arriving in full
  at 3,000. In third gear 485 Nm at 5,400 rpm is about 274 kW and 405 Nm at 7,000 rpm
  about 297 kW, so power builds to the top. Lower gears get less.
- **Conservative.** The tool refuses any value above BMW's limit. Peak power is at most
  stock, well below the current slots.
- **Comparable.** Slot 3 lets the owner compare Road with stock on the same road.
- **AntiLag off.** BM3's conversion switches it on in all four slots.

The stock limits are the gear table (550 Nm flat) and the 6MT torque limit, which falls
from 544 Nm at 5,300 rpm to 412 Nm at 7,000. BM3 describes the gear table as the next
limiter after the main one. Stock values above are the lower of the two.

### To settle before approval

1. **Is stock the right base?** The owner asked for it. It gives up the extra power of the
   current slot 3. The other way is a tuner's revision of that slot.
2. **Hardware.** The car has sport catalysts, charge pipes, an Eventuri intake and a SPEC
   clutch. Whether BMW's airflow model still fits is not established. Compare fuel trims
   and requested with actual load in the first log, before any full-load run.
3. **Inherited settings.** The converted copy arrives with the speed limiter off, and
   catalyst and OPF monitoring off. The tool leaves these alone. The owner decides.
4. **Pedal feel.** Driver demand is a shared table of percentages. If it asks for more
   than the limit allows, the last part of the pedal travel does nothing. Only a log shows
   this. Shaping the pedal would affect all slots.
5. **Does the limit act smoothly?** The DME may hold it with boost, throttle or ignition.
   Look for ignition cuts in the log.

### First drive

Flash, let the engine warm up, then compare Road with slot 3 in third gear at part
throttle on a dry, empty road. Log map slot, pedal, clutch torque target and actual, load,
fuel trims and ignition corrections. Stop at a fault message, misfire, new noise or a
correction on any cylinder that keeps returning. Full throttle comes after that log has
been read. Success is the owner's judgement of control, supported by a smoother rise of
torque in the log.

## Findings

| ID | Topic | State |
|---|---|---|
| S00 | Abrupt midrange | **Explained in part.** Current slots do not shape torque by engine speed. Slot 3 is flat at 650 Nm in every gear. Road v1 is the answer to test. |
| S01 | Turbocharger noise | Open. Needs a mechanical inspection, not a map. |
| S02 | Combustion, fuel, boost | Open. No log covers the current revision or the Eventuri intake. |
| S03 | Light-throttle jerk | Open. Needs a log of an event. The clutch and flywheel are equal suspects. |
| S04 | Sport display reads 80 | **Cause found.** Slot 3's HP gauge scale is 10. BM3 multiplies it by 8, so the full scale is 80 HP. Stock is 60, or 480 HP. Engine output is unaffected. |
| S05 | Access and switchable tables | **Closed.** Editor access works. 28 tables switch per slot. |

Questions for PTF support: does *Torque By Gear* scale the gear torque table? If so, 10 %
of slot 1's 1,000 Nm would leave 900 Nm in second, above what the engine makes, and have
no effect. That would fit the wheelspin. It is a hypothesis.
