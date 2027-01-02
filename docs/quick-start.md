# Quick start

Our four maps as they are, in your own bootmod3 (BM3) account. **See first [what they do](maps-vs-stock.md).**
To change values, or for more background, use [the long way](own-car.md). For a DCT or another
car this does not work, see [Another car](another-car.md).

> **At your own risk. We guarantee nothing and are liable for nothing.** This is a private
> experiment without warranty or support. A tune can damage the engine, clutch, gearbox and
> turbochargers, void warranty and insurance, and be illegal on your roads. PTF and BMW have nothing to
> do with it. If you do not accept that, stop here.

**You need:** an F87 M2 Competition with the manual gearbox, healthy on its present map. 100 RON. A BM3
licence with its map editor open (the free tuner profile form in BM3). A Linux or Mac computer with Python 3.12
(Windows: WSL). Tried on Linux only.

## 1. Install

```sh
git clone https://github.com/PoJD/S55ecu && cd S55ecu && ./tools/setup_cloud.sh
```

## 2. Put the maps into your account

Ask BM3 for a sign-in e-mail on <https://www.bootmod3.net/www/index.html#/login>. **Copy the link in it, do not open it.**
It is a password for a few minutes: paste it only into the tool, never into a chat, an issue or a screenshot.

```sh
.venv/bin/python tools/quickstart.py
```

It shows the disclaimer, checks the car, and asks twice for a plan's ID: once to copy your stock map, once to
fill the copy. Before each step it looks at your account again, and if something changed you get a new plan. Then it reads
everything back and signs out. Your other maps are not touched. Emission monitors, speed limiter and burbles
stay as they are, and the plan names any that is off. AntiLag goes off.

| It ends with | Then |
|---|---|
| **"S55 Road v2 quick start" is in your account** | Go on with step 3 |
| Stopped, after the first ID | The copy exists but is **not finished. Do not flash it.** Run the tool again, or delete the copy in BM3 |
| READBACK DOES NOT MATCH, or "writes were confirmed" | **Do not flash it.** Delete the copy in BM3 and start again. If it happens twice, open an issue |
| The account already has a map of that name | Not ours, or an older version. Rename or delete it yourself |
| This is not the car, or an unknown ROM | Stop. [Another car](another-car.md) |

## 3. Before you flash

All of it, or do not flash:

1. **A log of a calm drive on your present map, and it passes** [these points](log-review.md#what-a-calm-drive-must-show).
   A car that does not pass has a fault to repair first. No map cures it.
2. No warning light, no smell of fuel, no leak, no slipping clutch.
3. In the app, *S55 Road v2 quick start* shows the version that the tool printed. It, your present map and
   *Stock Tune* are downloaded to the phone. The last two are your way back.
4. **A supply of 20 to 50 A** is on the battery, as
   [PTF asks](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/572456961). Nothing else is plugged into the car's bus.

Then flash in the BM3 app by PTF's instructions. If it stops or fails: disconnect nothing, leave the ignition on,
and follow PTF's page above.

## 4. Drive

1. Calmly first, half throttle at most, a few minutes in every map, with a log. Switch maps: hold RESUME for 3
   seconds, then up or down.
2. **That log must pass the same points.** A channel that is missing, a gap or a very short log is not a pass.
3. Only then full throttle, on a dyno or closed track, one pull at a time, each log read before the next pull:
   first to 5,000 rpm, then to 7,000. [What ends the pulls](log-review.md#what-ends-the-pulls).

## If something is wrong

- **Smoke, smell of fuel, or a leak: stop where it is safe, engine off, get out and away.** Call for help if it
  burns. Do not start it and do not flash anything until the cause is found and repaired.
- **Rattle, misfire, oil or temperature warning:** lift, stop where it is safe, engine off. Have it looked at. Another map
  does not repair it, and it can hide it.
- **The car runs well but feels wrong, or a log does not pass:** no more full throttle. Your old map is the way
  back, flashed with the same care as in step 3.

Tell us how it went: open an issue with the *Result on a car* form.
