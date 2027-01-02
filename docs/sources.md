# Sources

Checked 2027-01-01. PTF answers for BM3, BMW for the car. A document describes the product,
a readback describes this account. Where they differ, both are written down.

## bootmod3

| Source | Used for |
|---|---|
| [User manual](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651) v3.1.1, 2026-02-09 | §1.1 sign-in, §12.15 Torque by Gear, §12.16 throttle, §12.17 AntiLag, Active Sound and burbles, §14 editor and version history, §15.1 tuner profile |
| [CustomROM tuning](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1969520645), 2024-07-23 | Map switching, shared and switchable tables, AntiLag warnings |
| [CustomROM release](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475521), 2024-07-23 | Slot buttons, RAM channels for logging |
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

- [M2 CS technical data](https://www.press.bmwgroup.com/global/article/attachment/T0302261EN/441458),
  BMW press, November 2019: 331 kW at 6,250 rpm, 550 Nm from 2,350 to 5,500 rpm. Confirmed by the
  auditor in the original sheet (A001). It is the reference for Road's output, not a statement about this car's parts.

The two bulletins are North American, hosted by NHTSA. European coverage is unchecked.
