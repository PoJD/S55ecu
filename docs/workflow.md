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
5. Paste the link into the chat. **This is for the owner with his own Claude session only.** Everyone else pastes it into
   the tool on their own computer, see [own car](own-car.md#3-sign-in-and-take-your-stock-map). The 8-digit code is not needed.

Claude passes the link to `tools/bm3.py login` on standard input. The session lives in the
memory of one background browser, and nothing is saved. Claude keeps it open until the owner
ends the session. It also ends after 12 idle hours, or **when the cloud container restarts
between two messages**, as on 2027-01-02. Then a new link is needed. So values are agreed
on an offline preview first, and one link covers all the work.

If the link is refused, request a new one. Do not send a password.

## Change a map

1. **Config.** Claude edits a file in `maps/` and explains it. The owner agrees to the
   values, and `status` becomes `approved`. This changes nothing in BM3.
2. **First approval, once per map.** `plan` finds no map with the config's name and
   offers to create it: BM3 converts the stock map to a CustomROM copy, which is then
   renamed. The owner approves this plan ID.
3. **Second approval.** `plan` now lists every table and setting that would change.
   The owner approves this plan ID. It covers the car, this map and its revision, the whole
   content before the change and every request that will be sent. If anything differs later,
   the ID does not match and nothing is written. An offline preview shows the same values,
   but its ID approves nothing. The session accepts only the approved requests, once, in
   order, for ten minutes. It cannot know who said yes. That stays Claude's duty.
4. **Readback.** `apply` reads the whole map again. Planned tables must match, and all
   others must be unchanged. BM3 itself stamps the save and fills in defaults for slots 2 to
   4, which is allowed if they equal slot 1.
5. **Flash.** The owner checks the map's settings in the app and flashes, offline.
   Keep the current tune in the account as the way back. The steps are in the
   [plan](plan.md), part 1.

Each map version has its entry in [CHANGELOG.md](../CHANGELOG.md). `plan` shows it and `apply`
writes it with the map: the section becomes the description the app shows in the map list, the
newest entry becomes the comment in BM3's version history. A changelog edit alone is also a
plan and needs its own yes. After a flash, Claude adds the date under *Flashes*.

If a write is refused or the readback differs, **do not flash that copy**. Claude reads
the map, reports what happened and proposes a new plan. The same goes for a change that stopped
after some of its writes, for example with the tables saved and the settings not. BM3's version history keeps the
state before the save.

## Record a drive

The drives and their order are in the [plan](plan.md).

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

Record every drive, not only pulls. The app keeps logs in the account, where Claude gets
them during a session. Note the slot, drive mode, fuel, and the time of anything odd.
