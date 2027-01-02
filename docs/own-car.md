# Trying these maps on your own car

For an **F87 M2 Competition with the six-speed manual**, a bootmod3 (BM3) licence and 100 RON
fuel. A DCT, an M3, an M4 or another software version: read [Another car](another-car.md) first.

**In a hurry, and happy with our values?** [Quick start](quick-start.md).

**No map file is shared here.** You take our torque curves, and the tools work them into a copy
of *your own* stock map, in *your own* BM3 account. They cannot flash. You do that in the app.

## Before you start

- **This is an experiment on your engine, at your risk.** No warranty, no support, no promise.
  The README says how far our own car has come. If it has not been flashed and logged, you would be first.
- **PTF did not make or approve this.** The tools drive BM3's web app in a browser signed in as
  you. We could not read PTF's terms on that. [By hand](#by-hand-without-the-tools) avoids it.
- **The car must be healthy** on its present map. More torque at high rpm finds weak plugs,
  coils, charge pipes, clutch and turbochargers. With stronger tunes than these, our own car slipped its original
  clutch and, by two teeth, its crank hub. Log the present map first.
- **Leave your emission monitors on.** Ours are off because our exhaust is not standard. Whether
  that, or a raised power, is legal on your roads and covered by your insurance is yours to find out.
- BM3 opens its map editor only with a [tuner profile](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651)
  (manual §15.1). Filling in the form is enough. The tools need the editor too, and exactly one car in the account.
- You need a Mac or Linux computer with Python 3.12 or later and some command line. Windows needs
  WSL. Tested only on Linux. A cloud session with an AI assistant works too, as for us.

## 1. Set up

Fork the repository if you may want to share results. A fork is public. Otherwise clone it.

```sh
git clone https://github.com/PoJD/S55ecu && cd S55ecu
./tools/setup_cloud.sh          # works on a computer too. Ends with all tests passing
mkdir -p ~/bm3                  # your maps and logs. Keep them out of the repository
```

## 2. Make your own config, offline

```sh
cp maps/road-v2.toml maps/my-road.toml
```

Edit `maps/my-road.toml`:

1. `name`: a new one, such as `"My Road"`. It becomes the map's name in BM3.
2. **Delete the `switched_off` line** if your exhaust is standard. Keep only what your hardware needs. Delete `[burble]` to keep BMW's burbles.
3. Add `version = "1.0"` and `description = "What this map is."` under `name`.
4. `status = "draft"` until you are content.
5. The curves. `nm` is the permitted torque at the clutch at each `rpm`. `gear1` to `gear6` is that
   gear's share of it. One to four `[[slot]]` blocks make one to four maps.

See the result, as often as you like, without any account:

```sh
.venv/bin/python tools/bm3.py table maps/my-road.toml
.venv/bin/python tools/bm3.py table maps/my-road.toml --at 2500,4000,5500,6000,6500,7000
python3 tools/map_charts.py maps/my-road.toml --out ~/bm3/pictures     # drawn against stock
```

More than 550 Nm or 350 kW is refused. 550 Nm is BMW's own peak, so its torque monitoring fits.
**Do not raise the two numbers in the code.** Above them, other tables matter that nobody checked here.

## 3. Sign in and take your stock map

Open <https://www.bootmod3.net/www/index.html#/login>, enter your e-mail, and **copy** the link BM3 sends. Do not open it. It
works once, for a few minutes, and it is a password for that time: **paste it only into the tool**, not into a chat, an issue or a
screenshot.

```sh
.venv/bin/python tools/bm3.py login                       # asks for the link and does not show it
.venv/bin/python tools/bm3.py pull "Stock Tune" --out ~/bm3/stock.json
.venv/bin/python tools/bm3.py plan maps/my-road.toml      # says at once if it is another car
```

Your session stays in the memory of a browser on your computer until `logout`.

## 4. Create the copy, then fill it

Nothing is written until you repeat a plan's ID. Read each plan before you do.

1. Set `status = "approved"`.
2. `plan` offers to convert your stock map to a CustomROM copy. `apply maps/my-road.toml --approve PLAN_ID`
   does it. Your stock map stays as it is.
3. Take the copy, and check your values against it offline, as often as you like:

   ```sh
   .venv/bin/python tools/bm3.py pull "My Road" --out ~/bm3/copy.json
   .venv/bin/python tools/bm3.py plan maps/my-road.toml --copy ~/bm3/copy.json --stock ~/bm3/stock.json
   ```

4. `plan` without files now lists every table and setting that would change. Look for
   *Switched off after this*. Then `apply` with its new ID.
5. It must end with **Applied and read back**. Anything else, or stopping between the two plans, leaves a copy that is **not
   finished. Do not flash it.** `plan` again shows what is missing. Or delete the copy in BM3.
6. `.venv/bin/python tools/bm3.py logout`.

To change a value later, edit the config, raise `version`, and repeat from *plan*.

## 5. Log, flash, log

1. Choose the log channels: `channels logging/road.toml`, then the same with `--approve PLAN_ID`.
   If the phone does not take them over, choose them in the app.
2. **Log a calm drive on your present map. It must pass** [these points](log-review.md#what-a-calm-drive-must-show). If it does not,
   repair the car first.
3. Everything in [Before you flash](quick-start.md#3-before-you-flash), then flash by PTF's instructions.
4. A calm drive, half throttle at most, in every slot. The same points must pass again.
5. Single pulls in third after that, first to 5,000 rpm, on a dyno or a closed track, each log read before the
   next. Then the rest as in the [plan](plan.md), part 1, from step 6.
   [What ends the pulls](log-review.md#what-ends-the-pulls).

[If something is wrong](quick-start.md#if-something-is-wrong): smoke, fuel smell or a leak means engine off and away from the car, not another flash.

To tell us how it went, open an issue with the *Result on a car* form.

## By hand, without the tools

In BM3, as an owner with the map editor turned on:

1. Convert *Stock Tune* to CustomROM and rename it.
2. Open *Maximum Permissible Clutch Torque 1* and note its rpm axis. Run `table` with `--at` and that
   axis. Enter the values for gears 1 to 6, the same in *Clutch Torque 2*. Repeat for Map 2 to 4, whose axis differs.
3. Raise *Maximum Torque Limit (6MT)* to the highest curve where it is below it. Never lower it.
4. **Set the other switchable tables of Map 2 to 4 to Map 1's values.** BM3 fills them with
   its own presets, with other ignition and lambda.
5. Turn AntiLag off. Conversion turns it on. Set the number of maps.
6. Compare every table with *Stock Tune*. The tools do steps 4 and 6 for you, which is their point.
