# Changelog

Every map change and every flash, newest first. A map's own section is also its description
in BM3, word for word, and its newest version number and entry go with the saved version.
`tools/bm3.py plan` and `apply` keep them equal. So change the section in the commit that
changes the map. Changes to the tools are in the Git history.

## S55 Road v2

Base: stock map. 100 RON. Torque limits are at the clutch, in the DME's model.

- Map 1: Road. 450 Nm at 2500, 550 at 5500, top 340 kW. 1st and 2nd gear reduced.
- Map 2: CS. 550 Nm, top 331 kW. Never below stock.
- Map 3: Linear. 400 Nm at 2500, still building at 6000, top 350 kW. 1st and 2nd gear reduced.
- Map 4: Road, more grip. As Map 1, with less torque in 1st to 3rd gear.
- Burbles in every map: 20 to 150 km/h, 1500 to 5500 rpm, 1.5 s, aggression 7. Sport and Sport Plus.
- Off: cold start noise, and as in every map of this car, catalyst and OPF monitors and speed limiter.

### 1.1, 2027-01-02

- Burbles as the owner had them in slot 1 of the tuner's map, now in all four maps. No table changed.

### 1.0, 2027-01-02

- First version. Of the tables, only torque limits, pedal and sport display differ from stock.
- Ignition, fuel, boost and burbles are BMW's in all four maps.
- Sport pedal in every drive mode.
- Sport display: 480 PS and 560 Nm full scale in all four maps.

## Flashes

None yet from this repository. The car runs the tuner's three-slot map.

## Account

- 2027-01-02: Description of S55 Road v2 now names what is switched off. Plan b14c7047d3dd. No
  value changed.
- 2027-01-02: The owner deleted the maps he no longer needs. Left: Stock Tune, S55 Road v2 and
  the tuner's current three-slot map.
- 2027-01-02: Log channels. Off: Boost Pressure (Deviation), Lambda, Load Target (Rel.),
  Relative Air Filling. BM3 did not store the planned RAM channel changes.
- 2027-01-01: Tuner profile filled in, so that maps can be edited.
