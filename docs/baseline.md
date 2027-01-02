# The car and its current tune

Checked 2027-01-01. **O** is the owner's account, **D** a dyno plot, **M** the map read
from the BM3 account, **L** a log from that account. Logs are in [`logs/`](../logs), other originals stay private.

## Car (O)

November 2019 M2 Competition, six-speed manual, 55,800 km in September 2026. Fuel is 100 RON.
Dates and distances are from the owner's service records.

| When | km | Work |
|---|---:|---|
| Feb and May 2020 | | Remus exhaust, then mid pipe |
| Aug 2020 | 18,300 | Charge pipes, plugs, lambda sensors |
| Sep 2020 | | BM3 CS+ map. Stage 1 and 2 were also tried in 2020 |
| Oct 2020 | 23,500 | Downpipes. No OPF, 200-cell catalysts |
| Nov 2020 to Nov 2021 | | Custom tune |
| Jun 2022 | 42,000 | Plugs |
| Oct 2022 | 45,000 | SPEC clutch and single-mass flywheel after the original slipped, fuel pressure sensor |
| Jul 2023 | 47,300 | Crank hub, timing, VANOS, compression test, Eventuri charge pipes and intake |
| Mar 2025 | | New battery. Found discharged in January 2027 after about two months parked |
| Jul 2026 | | Oil and filters, as every year |

- **The current map was last changed in 2021, before the Eventuri parts.** It was flashed again
  after they were fitted, without a log.
- With this exhaust the catalyst and OPF monitors must be off, or the car goes into limp mode.
- The crank hub had slipped two teeth, without valve contact. Compression was fine
  by the owner's account.
- Stock turbochargers. The mechanic suspects wear from louder whistling when moving
  off. Shaft play was not checked. The owner has it looked at with the yearly service in June 2027.
- Occasional jerk at light throttle since the car was tuned.

The tuned car kicks in the midrange and spins its wheels below fourth gear. Stock did not.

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
- **Its torque display is inflated.** *Torque Adjustment* turns the DME's torque into the shown
  value. Stock is one to one. Here 80 Nm shows as 200, and 550 Nm as 750 at 3,500 rpm.
  Readings from this display are no evidence of output.
- **Protection is loosened against stock.** The load monitor table is zeroed, as PTF's own
  table description suggests for higher output. The exhaust temperature limit is 1,100 instead
  of 1,000 C. Filling is no longer reduced for ignition retard, and only above 95 C intake
  temperature instead of 65 C.

## Logs (L)

67 logs from October 2020 to September 2021, all read. None has the map slot, individual
ignition corrections or clutch torque, and none is from stock, the CS+ map or the current
revision. The tuner correspondence ties the two logs of 2021-09-19 to slot 3 of an earlier
revision.

Average of the last six pulls and of Stage 1 (93 octane), from `tools/bm3_log.py`:

| rpm | 2,500 | 3,000 | 3,500 | 4,000 | 5,000 | 6,000 | 7,000 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Last tune, third gear, MAP bar | 1.4 | 2.0 | 2.3 | 2.2 | 2.3 | 2.4 | 2.3 |
| Last tune, air kg/h | 435 | 735 | 897 | 1,016 | 1,282 | 1,433 | 1,432 |
| Stage 1, fourth gear, MAP bar | 1.6 | 2.4 | 2.3 | 2.3 | 2.5 | 2.4 | 2.3 |
| Stage 1, air kg/h | 507 | 822 | 958 | 1,093 | 1,420 | 1,456 | 1,479 |

Boost is complete by about 3,000 to 3,500 rpm and then level. That is the kick both share.

Ignition drops of a single cylinder, 1.5 degrees or more, in full-throttle pulls:

| Map | Pulls | Seconds | Drops in 10 s |
|---|---:|---:|---:|
| Stage 1, 91 octane | 6 | 50 | 7.0 |
| Stage 1, 93 octane | 10 | 53 | 8.9 |
| First custom tune | 71 | 345 | 4.3 |
| Daily tune | 13 | 54 | 3.0 |
| CustomROM, first | 4 | 17 | 6.6 |
| CustomROM, last logged | 6 | 32 | 3.4 |

Most are above 6,000 rpm, up to about 4 degrees, and the knock flag was set in some. Cylinder 4
has the most in total. Long pulls in fourth have more than third. This is an indirect sign of
knock control at work and not proof of knock or damage.

## Converted stock copy (M)

BM3's own conversion of the stock map, made 2027-01-01 and never flashed. Of 755 editable
stock tables, 748 are identical in the copy, one differs (an axis of *Global RPM Limit*) and
six are absent. One slot is active. AntiLag is on for all four.

The conversion also moves the map from software 048983 to 020001. Of some 5,000 tables that
BM3 lists but does not let us edit, 64 differ from the stock map in values or axes, mostly for
catalyst heating, idle and engine start, and 11 are absent. Some of the axes look like misread
definitions. **All 64 are equal in the tuner's current map**, and only one other table differs there.
So Road v2 keeps the base the car already runs on. "Stock" in this repository means BMW's values
in the editable tables, not the factory file.
