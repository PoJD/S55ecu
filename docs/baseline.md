# BMW M2 Competition baseline

Initial project record, 2027-01-01. The public record uses owner statements (V1), application screenshots (B1) and two dyno plots (D1 and D2). The originals stay private. Reviewers can check the arithmetic here, but verifying the transcription requires access to the originals.

## Vehicle and gear settings (V1)

November 2019 F87 M2 Competition with the S55 engine and a six-speed manual gearbox. The owner initially estimated 53,000 km total and about 30,000 km since the tune. Treat these figures as historical estimates. Use a dated odometer reading when matching logs to hardware.

| Gear | Reported BM3 torque reduction |
|---|---:|
| First | 30% |
| Second | 10% |
| Third and higher | Unknown |

The owner already uses gear-based reduction. Its coverage across map slots remains unconfirmed. Applying these percentages to the dyno peak would not establish actual wheel torque.

## Dyno evidence

Both plots say “EWG corrected engine power in Hp”. They report corrected engine output. Peak power and peak torque may occur at different speeds.

| Source | Identifying feature | Peak power | Peak torque | Owner attribution |
|---|---|---:|---:|---|
| D1 | First image, cropped vertical axis | 579.5 Hp | 768 Nm | Earlier version |
| D2 | Second image, dated 2020-12-29 | 600.7 Hp | 769 Nm | Current high-output version |

The owner explicitly identified D2 as the higher, current version. D2 exceeds D1 by **21.2 Hp (3.66%) and 1 Nm**. Peak differences alone cannot establish repeatability, turbocharger load, knock or the cause of the change.

- The label Hp is preserved. D2 would be about 441.8 kW with metric horsepower or 447.9 kW with mechanical horsepower. Confirm the dyno convention before converting. The earlier 430 kW figure was a verbal estimate.
- D2 predates the BM3 map update in B1. The exact revision and active slot during the run remain unverified. Run conditions and hardware configuration are also incomplete.
- Neither plot measures the frequently used third slot.

## Existing calibration

**B1.** The app shows S55-OPF, CustomROM, 100 RON, three slots and an update date of 2021-11-01. It offers configuration export and duplication. These controls do not establish table access, the CustomROM generation or the exact contents of the DME. The disabled pedal sensitivity override does not establish a factory pedal curve. The configuration shows catalyst monitoring and OPF/PPF disabled. Verify the physical hardware and available diagnostics separately.

**V1.** The owner describes slots 1 and 2 as having the same high output, with burbles off and on respectively. Slot 3 feels similar to a CS calibration. The owner estimates about 350 kW and reports that the sport display peaks near 80 kW. Both figures remain unverified.

### Map comparison (2027-01-01)

The owner supplied the BM3 map details for the stock-derived CustomROM copy and the three-slot Jordan tune. All four displayed fields match exactly across the two map records (ROM, bootloader, software and calibration ID). BM3 lists the converted copy as never flashed.

This comparison covers map metadata only. It cannot verify the software currently installed in the DME, the values in individual tables, the number of enabled slots on the copy or its suitability for this car. Keep the converted copy as an offline reference. For the next comparison, use the existing Jordan slot 3 as the drivability baseline and record its gear reductions separately from the other slots.

## Service history and observations (V1)

| Approximate mileage | Initial owner account |
|---|---|
| 23,000 km | Performance tune |
| Around 43,000 km | Original clutch started slipping about 20,000 km after tuning |
| Around 43,000 km | Initial crank hub repair estimate, inferred from roughly 10,000 km since repair |
| 53,000 km | Initial mileage estimate. Owner reports the engine runs well |

The estimates above do not establish that the repairs coincided. Confirm service dates separately. Annual oil changes cover roughly 3,000–5,000 km. The owner reports adding at most about 0.1–0.2 L per year.

- **Turbochargers.** The stock units remain fitted. The mechanic commented on louder whistling by ear only. The driver reports a familiar whistle during spool, without a siren-like sound. Shaft play was never checked during that assessment. Bearing condition remains unknown.
- **Air path.** Sport catalyst exhaust, carbon charge pipes and an Eventuri intake installed after tuning. Establish which hardware was present for each log.
- **Driveline.** SPEC twin-disc clutch and single-mass flywheel.
- **Timing.** The owner reports a two-tooth timing slip, a subsequent two-pin crank hub repair and no valve-to-piston contact. No cylinder compression readings are available here.
- **Light throttle.** Occasional jerking. Its onset relative to the clutch, flywheel and intake changes remains unknown.

The events may have different causes. The [analysis plan](plan.md) keeps the questions separate. No numeric torque or power targets have been approved or validated.
