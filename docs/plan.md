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
2. Unplug the BM3 adapter from the OBD socket.
3. CTEK off. Start the engine and drive off at once. No idling in the garage.
4. It does not start: jump start from the terminals under the bonnet, or charge again.
5. Do steps 2 and 3 on the same day, one after the other.

## 2. Calm drive on the old map

1. BM3 app: channel list imported, Auto Log off, metric, absolute.
2. Warm the engine fully.
3. Stop. Connect the phone. Double-tap a gauge to start the log.
4. Ten minutes in second and third gear, 40 to 60 km/h. Lift, then press gently. Repeat often.
5. No full throttle. Remember roughly when it jerked.
6. Stop. Double-tap a gauge to end the log.
7. Drive on, 1.5 to 2 hours in all, mostly out of town. No long stops with the ignition on.

## 3. Flash

1. Before the drive, with internet: in Maps, tap the cloud at S55 Road v2, which shows
   **version 1.0**, at Stock Tune and at the current map. Each cloud must turn green.
2. Lock the AK Motion display.
3. Right after the drive, connect the CTEK. Ignition on, engine off, three minutes.
4. The car warns of the battery, switches itself off or shows under 12.4 V: stop.
5. Lights and climate control off. Driver's belt buckled in. CarPlay off. Phone on Do Not Disturb.
6. Connect the phone to the adapter. Maps, S55 Road v2, **Flash**, plain **FLASH**.
7. Leave the doors, the ignition, the adapter and the app alone until it confirms.
8. Adaptations: **Reset All**. Not DME Reset.
9. CTEK off. Unlock the display. Start the engine. No warning light, smooth idle.
10. Live Adjust: slot 1 is active.
11. Tell Claude it is flashed.

A failed or stuck flash: disconnect nothing, leave the ignition on, send a screenshot.

## 4. Advanced channels

1. Phone still connected to the car. Configure Channels, Advanced.
2. Channels are there: import `s55_road_channels.txt` again. Selected must show 20 of them.
3. Empty: open RAM Channel Source, choose nothing, send a screenshot.

## 5. Calm drive on Road v2

1. Slot 1. The same road, gears, speeds and ten minutes as in step 2, engine warm.
2. Half throttle at most.
3. At the end, a minute each in slots 2, 3 and 4: hold RESUME for 3 seconds, then up or down.
4. Phone back on the internet, open Datalogs. Tell Claude, and send a sign-in link if asked.
5. **Wait for Claude's answer before full throttle.**

## 6. Pulls in third

1. Warm oil, dry and empty road, 100 RON. Slot 1.
2. Log on. Two pulls in third, full pedal, 2,500 to 7,000 rpm. A minute of calm driving between.
3. Log off. Wait for Claude's answer.
4. Slots 2, 3 and 4 the same way, same place, similar temperature. One log per slot.

## 7. Long pulls

1. Only after step 6 is read and clean, and the turbochargers' shaft play was checked.
2. Three pulls in a row in third.
3. Long pulls in fourth, about ten seconds, on a dyno, a track or an open autobahn.

## Stop at once

Lift and end the test for a warning light, misfire, rattle, smoke or a smell of fuel. Send the log.

# Part 2: why, and how it is read

## 1. Battery

New in March 2025, registered in the car, and flat after about two months parked. At 12.0 V
the car switched itself off within ten seconds. During a flash that would interrupt the
write. The CTEK MXS 5.0 gives 5 A. PTF's troubleshooting page asks for 20 to 50 A, so here
the battery carries the flash and not the charger. The owner's earlier flashes of these maps
took about two minutes, also without a charger. 12.4 V is our estimate, not BMW's figure.

The car stands in an underground garage, where the CTEK cannot stay on overnight. So a few
hours of it only make the start possible, and the alternator, which gives far more, does the
rest on the drive.

## 2. Calm drive on the old map

For S03, the light-throttle jerk. There is no recent log and no calm log made for it. This one
gives the comparison that was missing: same road, same hardware, only the map differs.

**Read:** ignition steps of 6 degrees or more between two rows, per minute, in the first
second after a lift and in steady driving. The 2020 and 2021 logs have about 70 and 17 to 33.
Also lambda, trims, throttle angle and load around each jerk.

The long drive fills the battery. An AGM battery takes the last fifth slowly, hence up to two
hours. If it is flat again after a few days, test the battery, its warranty may still run.

## 3. Flash

The display blocks the CAN bus, by the owner's experience. Charger, lights, belt and doors
are BM3's own instructions. The manual (9) wants the stock tune and the new map downloaded
first, and *Reset All* (13) after a new tune. The app lists maps by itself but
does not download them: a grey cloud with an arrow is not a downloaded map (manual, 9).
Version 1.0 was set after the last change of values, so it proves the phone has the final map. Plain FLASH is the standard process (11.5). The
current map has the same software version as Road v2, so a full write should not be needed.

## 4. Advanced channels

They carry the map slot, ignition correction of each cylinder, clutch torque and the active
limit. Without them a log cannot show which limit acts, or tell retard from a normal change.
The phone offered none so far. The likely cause is in the [workflow](workflow.md).

## 5. Calm drive on Road v2

Slots differ only in permitted torque, which calm driving does not reach. Slot 1 is enough.
The last minutes prove that switching works and the slot is logged.

**Expected:** fewer and smaller ignition steps after a lift, since driver demand at light
pedal and burble ignition are BMW's again. If the jerk stays the same, the map was not its
cause. Mounts, clutch, flywheel, trims and the intake are next.

**To pass before full throttle:** the slot is logged, no knock flag, no lasting correction of one
cylinder, fuel trims within about 10 % in both banks (our limit, not BMW's), rail pressure
follows its target, no warning light.

## 6. Pulls in third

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
Shaft play comes first, because the mechanic suspects turbocharger wear (S01). Fourth at
7,000 rpm is far above any road limit.

## Later

The four slots are tuned from these logs until one is right. Then the last step, a
full-power motorway slot for fourth and fifth gear, with its own limits and evidence.
