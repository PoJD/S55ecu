# Manufacturer sources for the S55 project

Checked 2027-01-01. Use the document that covers the question. Verify its current revision and scope when making a decision. A general product page establishes platform features. The applicable technical guide, software IDs and measurements determine what we can conclude for a specific setup.

## bootmod3

| Source and scope | What it establishes | Limit for this project |
|---|---|---|
| [Official S55 page](https://www.bootmod3.com/collections/bootmod3-menu/products/bootmod3-s55-bmw-m3-m4-m2competition) and [CustomROM release](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475521), Map Switching and RAM channels, 2024-07-23 | The F87 M2 Competition platform supports up to four slots. BM3 lists an active slot channel, six individual ignition corrections and clutch torque channels. | Verify enabled slots and actual logged columns. Third gear alone cannot identify slot 3. |
| [CustomROM tuning](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1969520645), Map Switching example, 2024-07-23 | The example starts a tuner request with one enabled slot. Other tables are shared across slots. | The example uses V1 tables. The phone conversion does not establish a slot count, CustomROM generation or usable table set. |
| [User manual](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651), v3.1.1, February 2026, sections 7, 12.19 and 13 | CSV exports contain recorded data. Configuration exports transfer user settings. BM3 reserves DME Read and DME Reset for use under support direction. | Use a private CSV for [log review](log-review.md). Treat the current configuration export as opaque. Neither an export of settings nor a diagnostic button establishes table access. |
| [Map Editor](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475805), 2024-07-23, and manual sections 14–15.1 | BM3 documents a tuner profile, comparison tools and version history. Authorized tuner status is separate. | The observed iPhone app declined to open the full editor. The ability to create a copy gives no evidence of permission to inspect a tuner-created map. |
| [BIN export guide](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/3090907155), 2024-10-18, and manual section 14 | The editor offers a stock virtual read BIN for a matching ROM in the documented tuner workflow. Encrypted BM3 backups have a separate purpose. | A stock BIN cannot reveal changes in the existing three-slot tune. |

**Open integration question.** The public BM3 sources checked above do not document a public read-only API for account maps or an iPhone export of editable custom tables. Ask [BM3 support](https://www.bootmod3.com/contact) about supported access and permissions before relying on either. The [MCP review](bootmod3-mcp-review.md) describes a third-party implementation. Its sampling behavior and tests apply only to that revision.

## BMW

Start with [BMW Group AOS](https://aos.bmwgroup.com/?languageId=en_GB) for European repair information. Check production dates, market, model, engine, transmission, software level and fault conditions before applying a procedure. Record the document number, issuing region, revision and any superseding document. If full BMW information requires access we lack, leave applicability open. Keep any vehicle-specific lookup private.

### Bulletin screening for the reported light-throttle jerk

- [BMW North America SIB 36 01 21](https://static.nhtsa.gov/odi/tsbs/2021/MC-10194298-9999.pdf), 2021-04-07, Model and Situation. The F87 M2 Competition is listed. The symptom involves cold conditions, low speed and a large steering angle. A light-pedal report alone does not establish this pattern.
- [BMW SI B12 26 14](https://static.nhtsa.gov/odi/tsbs/2014/SB-10056719-9278.pdf), September 2014, Model. The engine list includes S55 but the production cutoff is July 2014. Exclude it for this November 2019 vehicle.

Both are BMW documents hosted by NHTSA. This public screening cannot establish current European coverage or replace a vehicle-specific service inquiry. No bulletin reviewed here establishes the cause of the reported jerk.

## Evidence for each decision

Record the claim, manufacturer link and section, version or bulletin revision, date checked, applicable vehicle or app conditions, observed evidence and remaining uncertainty. A screenshot establishes what the app showed. A log establishes what the recorded channels captured. A test establishes what the tested code did. Keep those conclusions separate.
