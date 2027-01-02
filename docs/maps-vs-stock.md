# The maps against the stock car

Four maps in one, switched with the cruise buttons: hold RESUME for 3 seconds, then up or down.

**Grey is stock, blue is the map.** Stock gives its full torque early and holds it, then fades. Maps 1,
3 and 4 start lower, build with engine speed and keep pulling where stock fades. Map 2 is stock plus
the longer pull of BMW's M2 CS.

| Map | Made for |
|---|---|
| 1 Road | Every day. Softer midrange, stronger top, first and second gear reduced |
| 2 CS | Stock's full midrange in every gear, with the M2 CS's top end |
| 3 Linear | The longest build-up, most like a naturally aspirated engine |
| 4 Road, more grip | Map 1, with less torque in first to third gear. From fourth gear they are equal |

<!-- generated: tools/map_charts.py -->

**S55 Road v2 1.1**

![Torque of each map against stock](images/torque.svg)

![Power of each map against stock](images/power.svg)

![Torque of each map by gear](images/gears.svg)

Permitted Nm in the highest gears, and the difference from stock:

| Map | 2,500 | 3,000 | 4,000 | 5,000 | 6,000 | 7,000 rpm | Top |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stock, published | 550 | 550 | 550 | 550 | 481 | 412 | 302 kW |
| 1 Road | 450 (-100) | 470 (-80) | 510 (-40) | 545 (-5) | 541 (+60) | 463 (+51) | 340 kW at 6,220 |
| 2 CS | 550 (+0) | 550 (+0) | 550 (+0) | 550 (+0) | 526 (+45) | 451 (+39) | 331 kW at 6,290 |
| 3 Linear | 400 (-150) | 420 (-130) | 470 (-80) | 520 (-30) | 550 (+69) | 477 (+65) | 350 kW at 6,720 |
| 4 Road, more grip | 450 (-100) | 470 (-80) | 510 (-40) | 545 (-5) | 541 (+60) | 463 (+51) | 340 kW at 6,220 |

Share of that torque in the lower gears:

| Map | Gear 1 | Gear 2 | Gear 3 | Gear 4 |
|---|---:|---:|---:|---:|
| 1 Road | 78% | 90% | 100% | 100% |
| 2 CS | 100% | 100% | 100% | 100% |
| 3 Linear | 80% | 92% | 100% | 100% |
| 4 Road, more grip | 65% | 78% | 90% | 100% |

<!-- end -->

## What else differs from stock

- **Pedal.** Comfort and Sport Plus get the quicker pedal curve of Sport.
- **Sport display.** Full scale 480 PS and 560 Nm.
- **AntiLag** is off. BM3's conversion would turn it on.
- **Burbles, on the project's own car only:** from 20 to 150 km/h and 1,500 to 5,500 rpm, 1.5 s, aggression 7 of 12, in Sport and
  Sport Plus. Stock ends at 80 to 90 km/h. This is BM3's own setting, laid over the tables at download.
- **On the project's own car only:** catalyst and OPF monitors and the speed limiter are off.

- **BM3's own *Torque By Gear*** is set to no reduction. The gears are in the curves instead.
- **Cold start noise** is off after BM3's conversion, at least on our car.
- **Maps 2 to 4 miss stock a little in three tables**, because BM3 gives those other axes: the compressor map
  above 1,594 kg/h, burble ignition timing by up to 1.4 degrees, and burble duration by up to 0.1 s. Map 1
  does not. Details in the [design](design.md#road-v2). Every plan lists them. Anything beyond these three stops the plan.

**Map 1 holds stock values for the rest:** ignition, lambda and fuel, boost control, knock control, temperature and
component protection, torque monitoring, rev limit and burble tables. **Maps 2 to 4 hold the same values** except for the three
tables above. Peak torque stays at BMW's 550 Nm. This was compared table by table on one car's stock map.

## How to read the pictures

- They show what the map *permits*, not what a dyno measured. Above about 6,000 rpm another
  limit in the engine computer may act first, see the [design](design.md). Logs will tell.
- Stock is BMW's own [data sheet](sources.md#bmw): 550 Nm from 2,350 to 5,230 rpm, then 302 kW to 7,000 rpm.
- Maps 2 to 4 have fewer points at high rpm in the software, so around 6,000 rpm they permit up to 4 % less
  than drawn.
- Below 2,500 rpm the turbochargers decide, not the map.

Made by `tools/map_charts.py` from the map's config. Pictures of your own config:
`python3 tools/map_charts.py maps/my-road.toml --out ~/bm3/pictures`.
