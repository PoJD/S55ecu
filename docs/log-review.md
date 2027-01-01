# Reviewing a BM3 recording

## Establish provenance and time coverage

Keep the original file outside the public repository. Record the source, export version, units and operating conditions privately. Use anonymous labels for comparisons. A file update date alone cannot identify the software running at the time of a measurement.

Check the first and last timestamps, ordering, duplicates, long gaps, empty columns and fixed values. Resolve time units and synchronize streams before joining them. Check the source and units of duplicate channels before selecting one.

## Select channels by question

| Area | Useful channels | Common error |
|---|---|---|
| Ignition | Engine speed, load, target and actual advance, individual corrections, detection flag if available | Treating ignition angles as corrections or a total as a cylinder-specific value |
| Fuel | Lambda target and actual by bank, fuel trims and fuel pressures | Averaging banks before checking differences |
| Boost | Target and actual pressure, ambient pressure, wastegate control, throttle | Mixing gauge and absolute pressure or comparing different measurement points |
| Torque | Pedal, gear, rpm, target and modeled clutch torque, active limits | Treating a DME estimate as a direct shaft measurement |

The [BM3 S55 channel list](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475521) covers individual ignition corrections and several clutch torque variables. Confirm availability in each export. See the [BM3 manual](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651) for Datalogs.

## Bound each conclusion

For each event, identify the interval, pedal changes, shifts, temperature and recurrence. Compare a similar interval without the symptom. Mark missing data explicitly. An ignition correction alone cannot prove detonation. A clean interval cannot rule out knock under other conditions.

For a consistency check, use simultaneous torque and speed at the same point in the drivetrain. The approximate relationship is P [kW] = M [Nm] × n [rpm] / 9549. Avoid combining peaks at different engine speeds. Preserve the printed power unit when the horsepower convention is uncertain.

## Report observations and alternatives

Separate observations, possible explanations and missing evidence. A recording alone cannot establish the present mechanical condition of the engine. Reproduce parser issues with synthetic inputs before publication.
