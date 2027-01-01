# The car and its current tune

Checked 2027-01-01. **O** is the owner's account, **D** a dyno plot, **M** the map read
from the BM3 account, **L** a log from that account. Originals stay private.

## Car (O)

November 2019 M2 Competition, six-speed manual, about 53,000 km. Annual oil changes.

- Tuned at about 23,000 km. The original clutch slipped about 20,000 km later.
- SPEC twin-disc clutch and single-mass flywheel. Two-pin crank hub after a slip of two
  teeth, without valve contact. No compression figures.
- Stock turbochargers. The mechanic heard louder whistling. Shaft play was not checked.
- Sport catalysts, carbon charge pipes and an Eventuri intake, all fitted after the tune.
- Fuel is 100 RON. Occasional jerk at light throttle, onset unknown.

He drives slot 3 most. It still hits too hard in the midrange and spins the wheels, even
in third.

## Dyno (D)

| Plot | Peak power | Peak torque |
|---|---:|---:|
| Earlier version | 579.5 Hp | 768 Nm |
| 2020-12-29 | 600.7 Hp | 769 Nm |

Corrected engine figures. Both predate the current map. Slot 3 was never measured. In 2021
the owner estimated it at about 530 HP and 650 Nm from an app. The latter equals its torque
limit below.

## Current map (M)

Three-slot CustomROM 1.2 by a professional tuner, last saved 2021-11-01, last flashed
2023-08-03. It is export-blocked and stays untouched.

| | Stock | Slots 1 and 2 | Slot 3 |
|---|---:|---:|---:|
| Clutch torque limit, every gear and speed | 550 Nm | 1,000 Nm | 650 Nm |
| Boost ceiling | 2,600 hPa | 2,800 hPa | 2,500 hPa |
| Maximum relative filling | 250 % | 250 % | 220 % |
| Torque By Gear, first / second | | 30 / 10 % in slot 1, off in slot 2 | 0 / 0 % |
| HP gauge scale, times 8 | 60 | 90 and 11 | 10 |

- **No slot shapes torque by gear or engine speed.** Each limit table is one flat number.
  The shared 6MT limit is 600 Nm to 2,500 rpm, then 1,000 Nm. Stock falls from 550 to
  385 Nm between 4,500 and 7,500 rpm.
- Slots 1 and 2 are the same apart from burbles, a lambda table, a pressure ratio table and
  the gauge. Slot 3 uses stock full-load base ignition.
- The reported 30 and 10 % reductions apply to slot 1 only. The map's own description says
  30-15-0. Slot 3, the one he drives, has none.
- The pedal table for a manual car differs from stock only at small pedal and low speed.

## Logs (L)

67 logs. The newest is from 2021-09-22, before the current revision. None has the map slot,
individual ignition corrections or clutch torque. The tuner correspondence ties the two
logs of 2021-09-19 to slot 3 of an earlier revision.

Third gear, full throttle, one of those two, from `tools/bm3_log.py`:

| rpm | 2,500 | 3,000 | 3,500 | 4,000 | 5,000 | 5,500 | 6,000 | 6,500 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Actual load, % | 52 | 79 | 89 | 90 | 93 | 96 | 86 | 85 |
| MAP, psi | 5 | 15 | 18 | 18 | 19 | 22 | 19 | 20 |

Load rises by about 70 % in roughly a second between the 2,500 and 3,500 bands, then stays
almost level and falls after 6,000. That matches the complaint: a sudden midrange and little
build-up after it. Load is not torque, and these pulls say nothing about today's hardware.

## Converted stock copy (M)

BM3's own conversion of the stock map, made 2027-01-01 and never flashed. Of 755 editable
stock tables, 748 are identical in the copy, one differs (an axis of *Global RPM Limit*) and
six are absent. One slot is active. AntiLag is on for all four.
