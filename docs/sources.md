# Sources

Checked 2027-01-01. PTF answers for BM3, BMW for the car. A document describes the product,
a readback describes this account. Where they differ, both are written down.

## bootmod3

| Source | Used for |
|---|---|
| [User manual](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651) v3.1.1, 2026-02-09 | §1.1 sign-in, §12.1 burble types, §12.5 flaps, §12.15 Torque by Gear, §12.16 throttle, §12.17 AntiLag, Active Sound and burbles, §14 editor and version history, §15.1 tuner profile |
| [CustomROM tuning](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1969520645), 2024-07-23 | Map switching, shared and switchable tables, AntiLag warnings |
| [CustomROM release](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475521), 2024-07-23 | Slot buttons, RAM channels for logging |
| [Release notes](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/485130241), read 2027-01-02 | Slot settings fixed in 2.0.9 of 2023-05-30 |
| [Map Editor](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475805), 2024-07-23 | Editing and versions |
| [BIN export](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/3090907155), 2024-10-18 | Authorized tuners only. Not used here |
| [S55 product page](https://www.bootmod3.com/collections/bootmod3-menu/products/bootmod3-s55-bmw-m3-m4-m2competition) | Platform and slot count |
| The web app 2.00.005, its dialogs and table descriptions | What each request and table does |

### Where BM3 differs from its documents

| Document | Seen in this account |
|---|---|
| Slots 2 to 4 start with stock values | They start with presets. Lambda, ignition, load, pressure ratio and burble tables differ from slot 1. The tool copies slot 1 instead. |
| 40 to 50 switchable tables (version 1.0) | 28 per slot in version 1.2 |
| Sign-in with a password | E-mail link or code |

The 28 cover torque by gear (2), boost ceiling, pressure ratio and compressor map (3), load
(3), full-load ignition and its correction (2), lambda and fuel scalars (5), knock detection
(8), burbles (4) and the HP gauge (1). Pedal, main torque limits, wastegate control and
partial-load ignition are shared by all slots.

### Unknown

- **No public API is documented.** The tools use the web app's own requests, signed in as
  the owner. PTF may change them without notice, and says the web app stays only for some
  time. Each run checks what it reads.
- **Terms of use.** The page is behind a human check and was not read. Whether PTF accepts
  automated use of an account is unknown. The owner can ask
  [support](https://www.bootmod3.com/contact). He decided on 2027-01-02 to do so only if others
  take this up.

## BMW

Use [BMW AOS](https://aos.bmwgroup.com/?languageId=en_GB) for repair information. Check
production date, market and software before applying anything.

- [SIB 36 01 21](https://static.nhtsa.gov/odi/tsbs/2021/MC-10194298-9999.pdf), 2021-04-07,
  lists this model. It concerns jerking when cold, slow and at large steering angles. The
  owner's description does not establish that pattern.
- [SI B12 26 14](https://static.nhtsa.gov/odi/tsbs/2014/SB-10056719-9278.pdf), 2014, ends with
  July 2014 production and does not apply.

- [M2 Competition specifications](https://newsroom.bmwgroup.com/global/download/9430d8ad-314c-4db8-8830-b52f28f76d3a/20260722124007089-132.pdf),
  BMW press, valid from 09/2018: 550 Nm from 2,350 to 5,230 rpm, 302 kW from 5,230 to 7,000, for the manual and the
  DCT. RON 98. This is *stock* in our [pictures](maps-vs-stock.md). Our stock map's limit agrees with it.
- [M2 CS technical data](https://www.press.bmwgroup.com/global/article/attachment/T0302261EN/441458),
  BMW press, November 2019: 331 kW at 6,250 rpm, 550 Nm from 2,350 to 5,500 rpm. Confirmed by the
  auditor in the original sheet (A001). It is the reference for Road's output, not a statement about this car's parts.

### The gearboxes

Checked 2027-01-02. The training documents are BMW's, in copies hosted by others.

| BMW document | Says |
|---|---|
| M2 Competition specifications, 09/2018 | The same 550 Nm and 302 kW for both. Ratios: manual 4.110, 2.315, 1.542, 1.179, 1.000, 0.846. DCT 4.806, 2.593, 1.701, 1.277, 1.000, 0.844, 0.671. Final drive 3.462 for both |
| M2 CS technical data, 11/2019 | 331 kW and 550 Nm. Ratios of both gearboxes, with one output for the car |
| [F87 training](https://bimmerpost.com/goodiesforyou/m/m2/f87/M2-technical-training.pdf), §4.2 | The manual is an adapted *K-transmission*, as in the F80 and F82. The DCT is the GS7D36BG, technically that of the F80 and F82. Written for the first M2, before the Competition |
| [F80/F82 training](https://archive.org/details/BMWTechnicalTrainingDocuments), ST1402, §4.2.1 | The manual was adapted to the higher power of the M3 and M4 |
| F82 GTS training, ST1601, in the same collection | The M4 GTS has the GS7D36BG with 600 Nm from 4,000 to 5,500 rpm and 368 kW |
| M DCT training, ST813, in the same collection | 520 Nm *transmittable torque* for the older GS7D36SG of the E9x M3 |

**No rating of the manual in a BMW or ZF paper was found.** 470 Nm is often quoted for the ZF GS6-45BZ. The
[one database](https://sixinline.hu/en/valto-kereso/valtok/gs6-45bz) we could read gives it for the F11 535i version only.
It may well be the nominal figure. BMW still sells this car with 550 Nm on the manual, so **our 550 Nm is BMW's own use
of the gearbox, not headroom we found**. The owner reports about 770 Nm with the tuner's map and the gearbox held. One car
is no rating, and its original clutch slipped by 2022. The DCT's 600 Nm in the M4 GTS are BMW's use in another car with its own
software. **None of this is a proven reserve** for either gearbox in an M2 Competition.

The two bulletins are North American, hosted by NHTSA. European coverage is unchecked.
