# Design of Road v2

Status 2027-01-02. What to do next is in the [plan](plan.md). Evidence is in the [baseline](baseline.md), documents in the
[sources](sources.md).

## What the owner wants

- A car that pulls like a naturally aspirated engine, as far as turbochargers allow.
- No kick in the midrange. The tuner's maps, and BM3 Stage 1 and 2 before them, all had it.
- No fade above 5,000 rpm. That was his complaint about stock. BM3's CS+ map drove best.
- Output about the M2 CS or somewhat above. Weaker than stock would not please him.
- Traction below fourth gear. Stock could be driven normally. First gear in the tuner's map
  was useless even with its reduction.
- The same pedal in every drive mode and slot, as in Sport. He uses the engine mode, through
  the M1 and M2 buttons, only to close the exhaust flaps quickly.
- Four Road versions in one map, switched at the wheel, until one is right.
- Ignition retard checked in every log, in long pulls as well.

**Later, as the last step:** a full-power motorway slot for fourth and fifth gear. It gets
its own limits and its own evidence. Nothing in Road prepares for it.

## Why stock fades and the others kick

- **Fade.** The stock 6MT torque limit is 550 Nm to 4,500 rpm, then follows 302 kW exactly to
  the red line: 481 Nm at 6,000 and 412 Nm at 7,000. Torque falls and power stays level.
- **Kick.** The tuner's slots set every limit to one high number, so torque arrives as fast
  as the turbochargers deliver it. Stage 1 logs show still more boost at 3,000 rpm.

## Road v2

[`maps/road-v2.toml`](../maps/road-v2.toml), values **approved by the
owner on 2027-01-02**. Written to BM3 the same
day. All its target tables read back right and all others are unchanged. Version 1.1 adds only the burble settings and
waits for the owner's yes to its plan. Not flashed. Base is the car's stock map. Third
gear, permitted Nm at the clutch:

| Slot | 2,500 | 3,000 | 4,000 | 5,000 | 6,000 | 7,000 rpm | Top | 1st / 2nd / 3rd gear |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Stock today | 550 | 550 | 550 | 546 | 481 | 412 | 302 kW | 100 / 100 / 100 % |
| 1 Road | 450 | 470 | 510 | 545 | 541 | 463 | 340 kW | 78 / 90 / 100 % |
| 2 CS | 550 | 550 | 550 | 550 | 518 | 451 | 331 kW | 100 / 100 / 100 % |
| 3 Linear | 400 | 420 | 470 | 520 | 527 | 477 | 350 kW | 80 / 92 / 100 % |
| 4 Road, more grip | 405 | 423 | 459 | 490 | 472 | 417 | 340 kW | 65 / 78 / 90 % |

Slot 4 reaches its 340 kW from fourth gear up. Slots 2 to 4 have no axis point at 6,000 rpm,
so they give up to 4 % less there than their curve. These are limits in the DME's torque
model, not dyno results.

Slots 1, 3 and 4 permit less than stock in the midrange. That is how the kick goes. They
permit more above about 5,000 to 5,500 rpm. Slot 2 is never below stock, so it shows
whether the owner misses the midrange.

- **Peak torque stays at BMW's 550 Nm.** The torque monitoring tables therefore stay stock.
  The tuner's map had the load monitor zeroed.
- **Protection stays stock:** ignition retard, intake temperature and exhaust temperature
  limits. The tuner's map had loosened all three.
- **The high-rpm factor stays stock.** *Torque Reduction Factor (Engine Speed)* falls from 1.00
  at 5,000 rpm to 0.65 at 7,000. The tuner set it to 1.00 everywhere. PTF describes it as
  always active. Its internal name and its stock neighbour, a reduction for hot coolant and
  oil, suggest part of the cooling protection. That is unresolved, so it is not touched.
- **Ignition, lambda and boost control stay stock.** The car runs on 100 RON.
- **Slots 2 to 4 are not stock to the last point.** BM3 gives three of their tables other axes, which
  we never move. Everywhere else the values are equal, also between the points.
  - *Compressor Map*: 5 kW of 59 too low above 1,594 kg/h. The most ever logged is 1,483.
  - *Burble Ignition Timing (Sport)*: up to 1.4 degrees earlier around 2,000 rpm, 0.4 later at 2,500.
  - *Burble Duration (Sport)*: up to 0.1 s shorter between two points.
- **Three BM3 switches are on, as in every map of this car:** catalyst monitor, OPF monitor and
  speed limiter off. They are not stock. Cold start noise is off too.
- **The turbochargers have room.** They moved about 1,440 kg/h in the 2021 logs, at 2.3 to
  2.5 bar. By proportion 350 kW needs roughly a tenth less air. This is an estimate.
- **Burbles are the same in all slots, since 1.1 as the owner had them** in slot 1 of the tuner's map: BM3's
  CUSTOM type, 20 to 150 km/h, 1,500 to 5,500 rpm, 1.5 s, aggression 7. He wants to keep that range. BMW's
  end at 80 to 90 km/h.
  - It is a setting, not a table. BM3 puts it over the tables when the map is downloaded, so **our readback
    proves the setting and not what reaches the car.** The burble tables in the map stay as in 1.0.
  - On the S55 it covers Sport and Sport Plus. Comfort keeps the map's own.
  - BMW's exhaust temperature limits for burbles stay. The tuner had raised two of them to 1,100 C. With a very hot
    exhaust they may therefore stop earlier than he is used to.
- **One pedal.** Stock has separate pedal curves for Comfort, Sport and Sport Plus, shared by
  all slots. Sport gives the same output earlier, full at 95 instead of 100 % of travel. Its
  curve goes into the other two, moving and from standstill. The exhaust flap tables stay
  stock, so the buttons still work the flaps. Torque monitoring already has to accept this
  curve in Sport.
- **Sport display.** Power to 480 PS and torque to 560 Nm, the same in every slot, so the needles
  show the difference between slots. The car accepts only fixed scales, such as 400, 480, 560
  and 640. The slots' estimates of 450 to 476 PS and 550 Nm therefore share one scale. The
  torque table has no slot versions anyway.
- **One mode difference remains.** Sport holds more boost ready at part load, by *Base Boost
  Pressure Bias*. Comfort may therefore still answer later after the same pedal movement.
  Raising it costs fuel and can affect the throttle and burbles, so it waits for a drive.

### To check in the first logs

1. Does another limit act above 6,000 rpm? If the high-rpm factor is always active, a rough
   calculation with the stock torque model gives about 337 kW at 6,500 and 315 kW at 7,000
   rpm in every slot. That is still above stock. *Boost Setpoint Limit* falls to 2.1 at high air
   flow and may hold the 350 kW slot. *Torque Limit Active* and *Load (Limit)* will tell.
2. Does the limit act smoothly or by ignition cuts?
3. Fuel trims with the Eventuri intake. BMW's airflow model was made for another intake.
4. Dead pedal travel near the floor in slots 1, 3 and 4. Driver demand is shared and not
   scaled down.
5. Ignition drops. Stage 1 had 7 to 9 in 10 s, the last logged tune 3.4. Road should have
   clearly fewer, since it asks for less cylinder filling.

### Before full throttle

- **Spark plugs** are from June 2022, about 14,000 km ago. The owner's interval is 20,000 km.
  He keeps them for now. Misfires or noisy ignition under boost would bring this up again.
- **Compression** was fine in July 2023, he says.
- **S01.** The mechanic suspects turbocharger wear from the whistle when moving off. The owner
  finds it normal. An open intake and hard charge pipes also make them louder. Road asks for
  less air than the tuner's map. The owner leaves the shaft play check to the service in June 2027.

## Findings

| ID | Topic | State |
|---|---|---|
| S00 | Abrupt midrange, fade at the top | **Explained from the tables.** Road v2 is the answer to test. |
| S01 | Turbocharger noise | Open. Shaft play check in June 2027, at the service. Logs can add boost against target and wastegate duty. |
| S02 | Ignition, fuel, boost | Open. Retard of single cylinders above 6,000 rpm in every tune logged. No log since the Eventuri parts. |
| S03 | Light-throttle jerk | Open, **two map causes found below.** |
| S04 | Sport display reads 80 | **Cause found.** Slot 3's HP scale is 10, times 8. Stock is 60. Road v2 has 60 in every slot. |
| S05 | Access and switchable tables | **Closed.** |
| S06 | Burbles vanish after a slot change | **Likely cause below.** |

### S03

It came with tuning in 2020, so the single-mass flywheel of 2022 did not start it, though it
passes more of it on. The owner asked whether ignition steps between idle and driving.

- The tuner left the base part-load ignition table at stock. He did not add a step there.
- **He raised driver demand at a light pedal for the manual car.** At 40 km/h and 6 % pedal it
  is 3.1 instead of 1.6, and at 20 % 10.9 instead of 8.6. The step onto the pedal is larger.
- **He set burble ignition 10 degrees later** and allowed burbles to 200 instead of 80 to
  90 km/h. Returning to the pedal then starts from a later angle.
- In the 2020 and 2021 logs, at under 30 % pedal, ignition moves by 6 degrees or more between
  two rows about 70 times a minute in the first second after a lift, and 17 to 33 times a
  minute in steadier driving. Some steps are 20 to 30 degrees at 4 to 9 % load. Torque control
  does this by design, and there is no stock log to compare. It is not proof of a fault.

Road v2 has stock driver demand, so the first cause goes. Since 1.1 it has the owner's burbles in Sport
and Sport Plus, so the second may stay. Comfort has BMW's. To test: five minutes at
30 to 70 km/h in second and third, lifting and returning gently, with the time of each jerk, then the
same in Comfort. Only in Sport: lower the aggression. In both:  mounts, clutch, flywheel, trims and the intake are next.

### S06

After switching to the slot without burbles and back, the burbles often stayed away until he
switched *active sound* on through BimmerLink.

- PTF's manual says of *Active Sound*: "Disabling may also turn off exhaust burble settings."
  The owner had it coded off. Restoring it brought the burbles back. This fits.
- The web app says the same on its button: "Disabling Active Sound will disable your burble."
- Slot 2's tables silence burbles in three places: duration 0, maximum speed 1,000 rpm and sport plus
  timing 0. Most burble tables, with their temperature and speed conditions, are shared by all
  slots. So a slot cannot fully define its burbles.
- **Slot 2 contradicts itself.** Over those silent tables its BM3 setting is CUSTOM with 2.5 s and aggression 10,
  the loudest of all, and the map's description calls it loud. The owner remembers it as silent. Slot 1 is CUSTOM
  with the values of Road v2, slot 3 is OTS, which are BM3's own values.
- **Why the slot change triggered it is unknown.** PTF fixed "Map Config settings across maps slots in multimap"
  in version 2.0.9 of 2023-05-30. That may be related, and the notes do not say more. The tuner's map was last flashed after that,
  on 2023-08-03. When the owner saw the fault is not recorded. Both maps are CustomROM 1.2, so nothing says that Road v2 is free of it.
- Identical burbles in every slot keep the question out of the first drives. Active sound has to stay on.

### Burbles off with open flaps

The owner wants this for long drives, in the final map and not in the first. Two ways:

1. **Comfort, with the AK Motion display holding the flaps open.** By his experience Comfort has no burbles but closes the
   flaps, and the display can hold them open. The pedal is the same in every mode, so Comfort drives like
   Sport except for the boost held ready. It needs no slot and no change. Not tried together yet.
2. **A slot with BM3's burble type OFF**, otherwise equal to the slot he drives. A slot change does not move the flaps. This is
   the supported way to silence one slot, where the tuner used zeros in tables. First it has to pass: ten changes there and back, with
   burbles each time. If they stay away, read active sound in BimmerLink **before** touching it, then
   switch the ignition off, lock the car for a few minutes and try again. That tells a coding change from a state in the DME.
