# Plan

**Part 1 is what to do, in order, with no explanation.** It goes to the car. **Part 2 is why,
and how the results are read.** The two are never mixed. A new step and its reason land in the
same commit. A step that is done leaves both parts, and its result goes to the
[baseline](baseline.md) or the [changelog](../CHANGELOG.md).

What the map does is in the [design](design.md). How changes reach BM3 is in the
[workflow](workflow.md). Status 2027-01-02: the car still runs the tuner's map.

# Part 1: what to do

## 1. Battery

1. Ignition off, car locked. CTEK on, set to car and AGM, for as long as you can stay near.
2. The BM3 adapter stays out of the OBD socket while the car stands.
3. CTEK off. Start the engine and drive off at once. No idling in the garage.
4. It does not start: jump start from the terminals under the bonnet, or charge again.

## 2. Calm drive on the old map

1. BM3 app: channel list imported, Auto Log off, metric, absolute.
2. Warm the engine fully.
3. Stop. Plug in the adapter and connect the phone. Double-tap a gauge to start the log.
4. Ten minutes in second and third gear, 40 to 60 km/h. Lift, then press gently. Repeat often.
5. No full throttle. Remember roughly when it jerked.
6. Stop. Double-tap a gauge to end the log.
7. Drive on, 1.5 to 2 hours in all, mostly out of town. No long stops with the ignition on.
8. Phone back on the internet, open Datalogs. Tell Claude, and send a sign-in link if asked.
9. Battery: CTEK on again while you can stay near, until it shows full, step 7 or 8. It never
   gets there, or the car is flat again within days: have a garage test the battery.

## 3. Flash

**Only after Claude has read the log of step 2 and written that it is fine.**

1. Only on a day the CTEK showed full, step 7 or 8. CTEK off. Ignition on, engine off, three
   minutes. The car warns of the battery, switches itself off or shows under 12.4 V: stop.
2. Lock the AK Motion display. Its screen must show no live values any more.
3. In the app, S55 Road v2 shows version 1.1. Download it again. It, the current three-slot map and Stock Tune have
   green clouds.
4. Lights and climate control off. Driver's belt buckled in. CarPlay off. Phone on Do Not Disturb.
5. Connect the phone to the adapter. Maps, S55 Road v2, **Flash**, plain **FLASH**.
6. Leave the doors, the ignition, the adapter and the app alone until it confirms.
7. Adaptations: **Reset All**. Not DME Reset.
8. Unlock the display. Start the engine. No warning light, smooth idle.
9. Live Adjust: slot 1 is active.
10. Tell Claude it is flashed.

A failed or stuck flash: disconnect nothing, leave the ignition on, send a screenshot.

## 4. Advanced channels

1. Phone still connected to the car. Configure Channels, Advanced.
2. Channels are there: import `s55_road_channels.txt` again. Selected must show 20 of them.
3. Empty: open RAM Channel Source, choose nothing, send a screenshot.

## 5. Calm drive on Road v2

1. Slot 1. The same road, gears, speeds and ten minutes as in step 2, engine warm.
2. Half throttle at most. If it jerks in Sport, drive the same stretch in Comfort.
3. At the end, a minute each in slots 2, 3 and 4: hold RESUME for 3 seconds, then up or down.
4. Phone back on the internet, open Datalogs. Tell Claude, and send a sign-in link if asked.
5. **Wait for Claude's answer before full throttle.**

## 6. Pulls in third

1. A dyno is best, a closed track is next. Warm oil, 100 RON. Slot 1.
2. Log on. One pull in third, full pedal, 2,500 to 5,000 rpm. Log off. **Go on only when Claude
   writes that it is clean.** A missing channel or a gap in the log is not clean.
3. Then one pull to 7,000 rpm. Wait again. Then a second one.
4. Slots 2, 3 and 4 the same way, same place, similar temperature. One log per slot.

## 7. Long pulls

1. Only after step 6 is read and clean.
2. Three pulls in a row in third.
3. Long pulls in fourth, about ten seconds, on a dyno or a track.

## 8. Share it

**Nothing goes out before the map is flashed and its logs are clean.** Audit A002 is closed.

1. Claude brings the status in the README and in `cars/` up to date, with the evidence.
2. Then post it, with a link to the README.

## Stop at once

Lift and end the test for a warning light, misfire, rattle, or a whistle that gets louder or turns
into scraping. Send the log.

**Smoke, a smell of fuel or a leak: stop where it is safe, engine off, get out.** No start and no
flash until the cause is found.

# Part 2: why, and how it is read

## 1. Battery

New in March 2025, registered in the car, and flat after about two months parked. At 12.0 V
the car switched itself off within ten seconds. During a flash that would interrupt the
write. PTF's troubleshooting page asks for a supply of 20 to 50 A and warns of 2 to 6 A on a low
battery. The CTEK MXS 5.0 gives 5 A, so with it the battery alone carries the flash. The owner's
earlier flashes took about two minutes without any charger, but on a healthy battery. This one
was deeply discharged, which can cost capacity that a voltage reading does not show.

**The owner decided on 2027-01-02 to flash on a full battery without a supply, as always.** The
auditor asks for a supply and a battery test (A001-1). The full charge and the three minutes
with the ignition on, longer than the flash, are what is left to catch a weak battery. 12.4 V
is our estimate, not BMW's figure.

The car stands in an underground garage, where the CTEK cannot stay on overnight. So a few
hours of it only make the start possible, and the alternator, which gives far more, does the
rest on the drive.

## 2. Calm drive on the old map

For S03, the light-throttle jerk. There is no recent log and no calm log made for it. This one
gives the comparison that was missing: same road, same hardware, only the map differs.

**Read** with `tools/bm3_calm.py`: surges of engine speed, compared with the jerks the owner
remembers, and ignition steps of 6 degrees or more between two rows, per minute, in the first
second after a lift and in steady driving. The 2020 and 2021 logs have about 70 and 17 to 33.
Also lambda, trims, throttle angle and load around each jerk.

It is read before the flash, for faults and trims that a new map would only hide.

The long drive fills the battery. An AGM battery takes the last fifth slowly, hence up to two
hours. If it is flat again after a few days, test the battery, its warranty may still run.

## 3. Flash

The display blocks the CAN bus, by the owner's experience. Locking it has been enough for him.
Values that still move on it would mean it still talks to the car. Charger, lights, belt and doors
are BM3's own instructions. The stock
tune, the new map in version 1.0 and the current map were downloaded on 2027-01-02, as the
manual (9) asks. Version 1.1 changes only burble settings, which BM3 puts into the map at download, so the
old download does not have them. *Reset All* follows a new tune (13). Plain FLASH is the standard process
(11.5). The current map has the same software version as Road v2, and 5,022 of the 5,023 tables
that cannot be edited are equal in both, so a full write should not be needed. BM3 decides. *Reset
All* also clears the fuel trims, so the trims of steps 2 and 5 compare only after some driving.

The saved map was compared with BM3's clean conversion on 2027-01-02, including the 5,023 tables
nobody can edit. None of those differ, and of the 875 editable ones only the 51 the plan changed.

**Off in this map, as in every map this car has had in BM3:** catalyst monitor, OPF monitor and
the speed limiter. Cold start noise is off as well. The first two follow from the exhaust. The
speed limiter does not. It stays off by the owner's final decision of 2027-01-02.

## 4. Advanced channels

They carry the map slot, ignition correction of each cylinder, clutch torque and the active
limit. Without them a log cannot show which limit acts, or tell retard from a normal change.
The phone offered none so far. The likely cause is in the [workflow](workflow.md).

## 5. Calm drive on Road v2

Slots differ only in permitted torque, which calm driving does not reach. Slot 1 is enough.
The last minutes prove that switching works and the slot is logged.

**Expected:** fewer and smaller ignition steps after a lift, since driver demand at light
pedal is BMW's again. The burbles are the owner's in Sport and BMW's in Comfort. A jerk only in Sport
points to them, and a lower aggression is the next step. If it stays the same in both, the map was not its
cause. Mounts, clutch, flywheel, trims and the intake are next.

**To pass before full throttle:** the slot is logged, no knock flag, no lasting correction of one
cylinder, fuel trims within about 10 % in both banks (our limit, not BMW's), lambda of each bank
follows its target and the other bank, rail pressure follows its target, no warning light. Each
needs its channel in the log, with plausible values and no long gaps. What is not logged has not
passed.

## 6. Pulls in third

One pull at a time, so that a problem shows once and not four times.

**The turbochargers are not checked first.** The mechanic suspects wear (S01), and we wanted their
shaft play checked before any pull. The owner decided on 2027-01-02 to leave it to the yearly
service in June 2027. Logs cannot replace that check, but they can warn: boost that lags its
target while the wastegate duty is higher than in earlier pulls ends the tests.

The first look at the torque curves. Third gear is the longest one without a cut in slots 1 to 3.

**Expected:** torque follows each slot's limit, with no kick at 3,000 rpm. Fewer ignition drops
than the last logged tune's 3.4 in 10 s. Above 6,000 rpm another limit may act. A rough
estimate is 337 kW at 6,500 and 315 kW at 7,000 rpm in every slot if the high-rpm factor
is always active. *Torque Limit Active* and *Load (Limit)* will tell. All five checks are
in the [design](design.md#to-check-in-the-first-logs).

**No longer pulls** if one cylinder keeps being corrected at the same engine speed, a
correction grows from pull to pull, rail pressure falls away from its target, or the knock
flag is set.

## 7. Long pulls

The old logs show most ignition drops here, and short pulls miss them. Heat builds up as well.
Fourth at 7,000 rpm is far above any road limit.

## 8. Sharing

The owner wants to offer the maps to others, in a Facebook group and on Instagram. Until the car
has driven them, a reader would be the first to try. The way for others is ready: [own car](own-car.md),
[another car](another-car.md). He will ask PTF about automated use of the web app only if this grows.

## Later

The four slots are tuned from these logs until one is right. Then the owner's slot gets a twin
without burbles for long drives, see [design](design.md#burbles-off-with-open-flaps). Then the last step, a
full-power motorway slot for fourth and fifth gear, with its own limits and evidence.
