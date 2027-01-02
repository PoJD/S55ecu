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

```sh
.venv/bin/python tools/quickstart.py
```

It shows the disclaimer, checks that the car is the right one, and asks twice for a plan's ID: once to copy your
stock map, once to fill the copy. It reads everything back and signs out. Your other maps are not touched.
Your emission monitors and speed limiter stay as they are.

## 3. Flash

In the BM3 app, by PTF's instructions:

1. Log a calm drive on your present map. Download that map and *Stock Tune* to the phone, as a way back.
2. **Charger that supplies 20 to 50 A** on the battery. Download and flash *S55 Road v2 quick start*.

## 4. Drive

1. Calmly first, half throttle at most, a few minutes in every map, with a log. Switch maps: hold RESUME for 3
   seconds, then up or down.
2. Full throttle only when that log is clean, on a dyno or closed track, one pull at a time. [Reading a log](log-review.md).

**Stop and flash your old map** for a warning light, misfire, rattle, smoke, smell of fuel or a slipping clutch.

Tell us how it went: open an issue with the *Result on a car* form.
