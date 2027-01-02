# Working together from a phone

The owner needs the phone and the chat. Everything else runs in the cloud session.

## Sign in

1. The owner asks for a session.
2. On the phone, open <https://www.bootmod3.net/www/index.html#/login> and **turn the
   phone to landscape**, then reload. In portrait the page only offers the app.
3. Tap **Sign in**, enter the account e-mail and send. Pass the human check if one
   appears. That step is always the owner's.
4. In the e-mail, **hold the sign-in link and copy it. Do not open it.** It works once,
   for about 15 minutes.
5. Paste the link into the chat. The 8-digit code is not needed.

Claude passes the link to `tools/bm3.py login` on standard input. The session lives in the
memory of one background browser, and nothing is saved. Claude keeps it open until the owner
ends the session. It also ends after 12 idle hours, or **when the cloud container restarts
between two messages**, as on 2027-01-02. Then a new link is needed. So plans are approved
before a sign-in where possible, and one link covers all the work.

If the link is refused, request a new one. Do not send a password.

## Change a map

1. **Config.** Claude edits a file in `maps/` and explains it. The owner agrees to the
   values, and `status` becomes `approved`. This changes nothing in BM3.
2. **First approval, once per map.** `plan` finds no map with the config's name and
   offers to create it: BM3 converts the stock map to a CustomROM copy, which is then
   renamed. The owner approves this plan ID.
3. **Second approval.** `plan` now lists every table and setting that would change.
   The owner approves this plan ID. The ID covers every new value and the whole content
   of the map before the change, so it can come from an offline preview. If anything in
   the live map, its settings or the config differs, the ID does not match and nothing
   is written. A preview from a copy whose settings BM3 had not filled in yet does not match:
   this happened on 2027-01-02, with equal tables.
4. **Readback.** `apply` reads the whole map again. Planned tables must match, and all
   others must be unchanged. BM3 itself stamps the save and fills in defaults for slots 2 to
   4, which is allowed if they equal slot 1.
5. **Flash.** The owner checks the map's settings in the app and flashes, offline.
   Keep the current tune in the account as the way back. Before the flash:
   - **Lock the AK Motion display.** Otherwise it blocks the CAN bus and the flash, by the
     owner's experience with this car.
   - Charge the battery fully. No flash while the car warns of a discharged battery. PTF's
     flash troubleshooting page asks for a 20 to 50 A charger. The owner's gives 5 A.
   - Connect a battery charger. Lights and climate control off, driver's belt buckled in.
     Leave the doors alone until it ends. These are BM3's own instructions.
   Afterwards, *Reset All* adaptations, as the BM3 manual advises after a new tune.

Each map version has its entry in [CHANGELOG.md](../CHANGELOG.md). `plan` shows it and `apply`
writes it with the map: the section becomes the description the app shows in the map list, the
newest entry becomes the comment in BM3's version history. A changelog edit alone is also a
plan and needs its own yes. After a flash, Claude adds the date under *Flashes*.

If a write is refused or the readback differs, **do not flash that copy**. Claude reads
the map, reports what happened and proposes a new plan. BM3's version history keeps the
state before the save.

## Record a drive

Before the first flash, one calm log on the old map: second and third gear, 40 to 60 km/h,
lifting and gently pressing the pedal. The same after the flash compares the jerk, S03.

The channel choice is stored in the account. `tools/bm3.py channels logging/road.toml` shows
what would be selected, and saves it with `--approve PLAN_ID` after the owner's yes.

On 2027-01-02 BM3 accepted both approved saves, but only the standard channels changed. The
phone did not take even those over. What works for standard channels is the app's own
*Export* and *Import* of the list, a text file with the sections `DEFAULT` and `OTHER`.

The phone offered no advanced (RAM) channels while the car was not connected. It named ROM
6MC9EEEB. In the account, that is the label of the tuner's CustomROM maps. A CustomROM map
converted from stock on this account is labelled 020001 instead, with the same software and
calibration version, and the account lists its RAM channels under 020001. Our guess is that the app
finds no list for the other label, and that the channels appear after Road v2 is flashed or the
car is connected. If not, *RAM Channel Source* may point the app to S55-OPF, 020001. Any other
source could read wrong addresses.

The account already had these RAM channels on, but no log so far has them:

- bootmod3 Map Slot, Torque at Clutch (Actual) and (Target), Torque Limit Active (Flag)
- Ignition Timing Corr. Cyl. 1 to 6, next to the usual six ignition angles
- Load (Actual), (Target) and (Limit), boost setpoint, HPFP actual and target
- Lambda of both banks, intake temperature, throttle angle, pedal, gear, engine speed

Record every drive, not only pulls. The app keeps logs in the account, where Claude reads
them during a session. Note the slot, drive mode, fuel, and the time of anything odd.

### Order of a test

1. Warm oil. Ten minutes of ordinary driving in each slot. Claude reads the log.
2. Two pulls in third, 2,500 to 7,000 rpm, in one slot. Claude reads the log.
3. Three pulls in a row in third, then **long pulls in fourth**, about ten seconds. The old
   logs show most ignition drops there, which short pulls miss. Fourth at 7,000 rpm is far
   above any road limit, so this belongs on a dyno, a track or an open autobahn.
4. The next slot, in the same place and temperature.

Lift at once for a warning light, misfire, rattle, or smoke. Do not go on to longer pulls if
a cylinder keeps being corrected at the same engine speed, if the correction grows from pull
to pull, if fuel pressure falls away from its target, or if the knock flag is set.
