# Another car, such as a DCT

The tools work only with cars that have a profile in [`cars/`](../cars). That is on purpose: a
torque limit written to a table that your gearbox ignores looks fine and does nothing, or worse.
This page shows how to check your car yourself, and what to send so that we can add it.

Read [Trying these maps on your own car](own-car.md) first. All its warnings apply, and **you would be the first one**.

## The M2 Competition with DCT

The engine is the same. This is what we know from one manual car's stock map, and what we do not.

| | |
|---|---|
| **Same** | BMW gives both gearboxes 550 Nm and 302 kW in the M2 Competition, and 550 Nm and 331 kW in the M2 CS. In our stock map *Maximum Torque Limit (DCT)* and *(6MT)* hold equal values. |
| **Strength** | BMW runs the same type, GS7D36BG, with 600 Nm in the M4 GTS. See [the gearboxes](sources.md#the-gearboxes). That is another car with its own software. It makes 550 Nm plausible and proves no reserve in yours. |
| **What BM3 calls it** | We have seen only *Manual*. The tools also know the word *DCT*, letter for letter. **With any other word they write nothing**, since it does not say which limit table your gearbox uses. |
| **Other table** | So the shared limit of a DCT should be `KL_MDKMX_ATL_DKG`. Not confirmed on a car. |
| **Seventh gear** | The gear tables have rows for it, and a curve takes `gear7`. BM3's own Torque By Gear stops at 6th. |
| **Other ratios** | The DCT is shorter: first 4.806 against 4.110, second 2.593 against 2.315, third 1.701 against 1.542. The same Nm push about 17, 12 and 10 % harder. For our traction multiply `gear1` to `gear3` by about 0.86, 0.89 and 0.91. |
| **Open: gearbox software** | The gearbox's own computer can ask the engine for less torque. BMW's figures show that this leaves 550 Nm and 302 kW in this car. Whether your software also lets 340 kW through, only a log can show. BM3's gearbox flash changes that software. Say if you have one. |
| **Open: pedal** | The map has extra *Automatic* pedal tables for Sport Plus. With `pedal = "sport"` the tools change only the normal ones. If Sport Plus still feels different, that is why. |
| **Open: shifts** | A DCT cuts torque at every shift. In a log that looks like ignition retard. Read pulls within one gear. |
| **Open: launch control** | Nobody looked at it. Do not use it with these maps. |

An M3, an M4, an M2 without OPF or another software version needs the same steps. Expect more differences.
An engine other than S55 is out of scope.

## 1. Draft a profile, offline

Sign in and pull your stock map as in [step 3](own-car.md#3-sign-in-and-take-your-stock-map). `plan` refuses
your car and names what differs. Then:

```sh
.venv/bin/python tools/bm3.py car ~/bm3/stock.json > cars/f87-m2c-dct.toml
```

This reads your file only. It writes names and limits, no table contents. Check every line:

- `engine_type`, `transmission`, `chassis`, `stock_rom`: what BM3 says about your car. Leave them.
- `gears`, `engine_limit`: from the gearbox. The tool takes them from BM3's word, *Manual* or *DCT*, and refuses another pair. **If it prints NOT KNOWN**, they are a
  guess and every live plan is refused. Open an issue with the word, your gearbox and how you know it. We add the word to the list in the code.
- `stock_nm`: the highest value of that limit. **If it is not 550, stop and open an issue.** The 550 Nm and 350 kW
  limits rest on the M2 Competition and M2 CS.
- `bmw_nm`, `bmw_kw` and their ranges: BMW's published output for your car, with the sheet named in `evidence`.
  Find it on [newsroom.bmwgroup.com](https://newsroom.bmwgroup.com). The pictures draw it as stock.
- `red_line`: from *Global RPM Limit*. The tools refuse a map whose limit differs, since power is checked up to it.
- `name` and `evidence`: yours to write. `status` stays `candidate`.

Put `car = "f87-m2c-dct"` in your own config in `maps/`, and try it with `table`.

## 2. Make the copy and compare it

A candidate needs one more word on every `apply`: `--unproven`. It says that you know nobody has done this before.

1. `plan`, then `apply maps/my-road.toml --approve PLAN_ID --unproven`. This makes the CustomROM copy. It changes no table values yet.
2. Pull the copy and draft again with both files:

   ```sh
   .venv/bin/python tools/bm3.py pull "My Road" --out ~/bm3/copy.json
   .venv/bin/python tools/bm3.py car ~/bm3/stock.json ~/bm3/copy.json
   ```

3. Take over `converted_rom` and the three `conversion_` lines. They are what BM3's conversion did by itself. Without them the second plan is refused.
   The last two comments must say **none**: no changed values, no lacking slot tables. If not, stop and open an issue.
   `conversion_resampled` names tables that slots 2 to 4 cannot hold exactly. Ours are compressor map, burble timing and burble duration. **If yours
   names anything else, above all ignition, lambda, knock or load, stop and open an issue.**
4. Preview offline with `--copy` and `--stock`. In the list, your own gearbox's *Maximum Torque Limit* must appear, not the other one.
5. `plan` and `apply --unproven` again. It must end with **Applied and read back**.

That is enough for a first pull request. The status then becomes `readback`.

## 3. Drive it, if you want to go on

First with the present map, then with the new one, always with a log:

| Log | Shows |
|---|---|
| Calm drive on the present map | What is normal for your car |
| The same drive on the new map, a minute in every slot | It runs, slots switch, fuel trims stay normal |
| One pull in third to 5,000 rpm, then to 7,000 | Torque follows your curve. So the right table was changed |
| The same in the other slots | Slots differ as planned |
| Three pulls in a row, and a long one in fourth | Heat, and ignition retard that short pulls miss |

Stop rules are in [Reading a log](log-review.md#what-ends-the-pulls). These channels decide, next to those in [`logging/road.toml`](../logging/road.toml):
*Torque at Clutch (Actual)* and *(Target)*, *Torque Limit Active (Flag)*, *Map Slot*, *Gear*, the six ignition corrections,
lambda of both banks, rail pressure and boost with their targets.

**Evidence, not proof,** is a slot with less torque than stock: clutch torque stays at your curve where your stock log goes higher, *Torque Limit
Active* says so, and another slot with another curve differs in the same way. Clutch torque is the engine computer's own estimate. Following a
curve alone does not show which limit acted, or that the gearbox is watched correctly.

## 4. Send a pull request

Put in:

- `cars/f87-m2c-dct.toml`, still a `candidate`. We change the status after the review.
- your config in `maps/`, without `switched_off`, or with the reason for it
- your logs, if you accept that they are **public, with speed, date and time**. Only through this check, which refuses unknown columns:

  ```sh
  .venv/bin/python tools/bm3.py logs --out ~/bm3/logs      # then keep only those to publish
  python3 tools/log_store.py ~/bm3/logs f87-m2c-dct        # into logs/f87-m2c-dct/
  ```

- the answers the form asks for: car, hardware, fuel, gearbox software, the output of `car`, the end of `apply`, what you felt.

**Leave out:** pulled maps and any other JSON, table contents from BMW or a tuner, VIN, e-mail, map IDs,
sign-in links, and screenshots that show one of them. A pull request cannot be made unseen again.

If you would rather not use Git, open an issue with the same content, without the logs.

## 5. What we do with it

1. Read the change, check the logs with our own tools, and ask.
2. Settle the open points above for your car, and change the tools where yours differs.
3. Independent audit of that change.
4. Merge, when the owner agrees. The profile becomes `readback` if the map was stored right, and `driven` if the
   logs are clean as well, with your evidence in its `evidence` line.

From then on others with the same car and software can use it without `--unproven`. It stays their own risk.
