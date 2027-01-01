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

Claude passes the link to `tools/bm3.py login` on standard input. The session lives in
the memory of one background browser. It ends with `logout` or after 45 idle minutes,
and nothing is saved.

If the link is refused, request a new one. Do not send a password.

## Change a map

1. **Config.** Claude edits a file in `maps/` and explains it. The owner agrees to the
   values, and `status` becomes `approved`. This changes nothing in BM3.
2. **First approval, once per map.** `plan` finds no map with the config's name and
   offers to create it: BM3 converts the stock map to a CustomROM copy, which is then
   renamed. The owner approves this plan ID.
3. **Second approval.** `plan` now lists every table and setting that would change.
   The owner approves this plan ID. If the map or the config changed in between, the
   ID no longer matches and nothing happens.
4. **Readback.** `apply` reads the whole map again. Planned tables must match, and all
   others must be unchanged.
5. **Flash.** The owner checks the map's settings in the app and flashes, offline.
   Keep the current tune in the account as the way back.

If a write is refused or the readback differs, **do not flash that copy**. Claude reads
the map, reports what happened and proposes a new plan. BM3's version history keeps the
state before the save.

## Record a drive

In the BM3 app, add these channels if the car offers them: **bootmod3 Map Slot**, torque
at clutch target and actual, and ignition correction for cylinders 1 to 6. Share the CSV
privately. Note the slot, drive mode, road and the time of anything odd. The logs so far
lack all of these channels.
