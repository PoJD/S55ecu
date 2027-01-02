# A002 · Other cars, the planner and Quick Start

**OPEN · 2027-01-02. Hold the public write workflow and wider rollout.**
The tested stock-map checks work, but the destination can contradict them.
A correct plan ID can authorize a stale configuration. The new path also
accepts a draft. Do not rely on Quick Start to establish compatibility.

Reviewed `main` at `801d884bd3b9cb3325cbc3a99357a66a53d38feb`, including
`d29cd6c8484b4356d811ef7fd89c1969fd5486be`. All references below are to
that tree. The Road v2 curves did not change since A001. The file now selects
a vehicle profile and explicitly names three disabled settings. A001 stays
closed for its own revision. Its first-flash and full-load holds remain.
This report approves no write, calibration, drive or flash.

## Decisions for the maintainer

| Priority | Findings | Decision |
|---|---|---|
| Blocker | 1–3 | Establish the destination, the actual operating range and fresh consent before any account mutation. |
| High | 4–6 | Keep a draft out of Quick Start, distinguish a new copy from an existing map and disclose deviations before asking for approval. |
| High | 7 | Correct the public safety and recovery instructions before directing drivers to them. |
| Privacy | 8 | Keep the sign-in link out of visible terminal input and public support material. |

## Manufacturer evidence checked 2027-01-02

- BMW, [M2 Competition specifications](https://newsroom.bmwgroup.com/global/download/9430d8ad-314c-4db8-8830-b52f28f76d3a/20260722124007089-132.pdf),
  09/2018, p. 1 Power Unit and p. 2 Transmission. The sheet gives 550 Nm
  at 2,350–5,230 rpm and 302 kW at 5,230–7,000 rpm. The manual and DCT
  ratios and the common 3.462 final drive match the project. The first
  three gear ratio differences round to 17%, 12% and 10%. These figures
  establish neither a modified calibration's safety nor its active limit table.
- PTF, [bootmod3 user manual](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651),
  v3.1.1, page rev 6, 2026-02-09, §§12.5–6, 12.15, 14.1 and 15.1.
  Speed limiting and emissions monitoring are separate settings. The map
  editor is ROM-specific. Tuner setup is required to edit Stock Tune.
- PTF, [CustomROM Tuning](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1969520645),
  rev 23, Map Switching, and [Map Editor Release](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475805),
  rev 20, Core and Related, both 2024-07-23. Four calibrations share one
  map. The exact conversion inventory and correct DCT table for each
  software version require additional evidence.
- PTF, [Flash Failure Troubleshooting](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/572456961),
  rev 8, Battery Charge Issues and bus devices, source copy checked in A001
  and reviewed again today. The 20–50 A guidance in the public guides agrees
  with PTF. It does not establish that a vehicle with a fault is safe to program.

I did not inspect a live account, private tables, a vehicle, a DCT conversion,
BMW vehicle-specific service data or live BM3 response contracts. I did not
independently verify the training copies cited for the M4 GTS. The findings
below concern the local decisions under specified inputs. No evidence here
shows that a real vehicle received an incompatible map.

## Method and controls

`./tools/setup_cloud.sh` passed all 71 tests. I repeated three cases through
the project's Chromium test harness, with the browser routed to FakeBM3.
Other probes used local fixtures, copies of the fake responses and the real
`Approval` sequence check. No sign-in to BM3 or real write took place.

For the Chromium cases use `tests/test_session.py`'s Quick Start helper,
`tests/test_plan.py`'s CONFIG and CHANGELOG and a fresh fake for each case.
Supply the displayed ID only for the steps under test. For Road v2 probes
use `quick_config()`, the stock fixture with its listed stock ROM, and set
the final horizontal knot of the shared manual and both stock gear limits
to 7,500 before calling `fake.converted`. Keep the generated slot axes.
Use a single vehicle, matching profile metadata and a distinct converted
ROM on the target record and tree. Reset the control between changes.

- The normal new-copy case required acceptance and two separate plan IDs.
  Declining, a wrong first ID, a different vehicle or another tuner's
  protected target produced zero writes. A wrong second ID left only the
  already approved conversion and rename. The first step persists.
- Altering the stock record's engine, chassis, transmission or ROM one at
  a time stopped planning. The ordinary CLI rejected a candidate without
  `--unproven` even with the correct ID. Quick Start refused the candidate.
- `tools/bm3_session.py:30–38,142–161` still limits writes to the five
  listed operations. I found no direct flash path and no interactive
  Quick Start write without the disclaimer and the applicable ID. The
  same-user trust and redirect limitations in A001 still apply. The plan
  ID checks consistency, with no independent proof of who approved it.

## Findings

### A002-1 · Blocker · Conflicting target identity passes

`tools/bm3.py:73–98,238–248`, `tools/bm3_plan.py:89–99,287–310,408–424`.
**Confirmed.** Stock metadata is checked. The target checks cover vehicle
identity, protection and ownership flags but do not reconcile the target's
engine, chassis, transmission or ROM with its expected conversion.

- In the Chromium harness, set the fake's newly converted record to report
  DCT through `odd` while stock and the profile remain manual. Expect a stop
  before rename. Quick Start renamed it, saved tables and settings and
  reported success after both IDs.
- With an existing same-vehicle copy, separately change its transmission,
  engine type, chassis or listed ROM. All four reached a simulated save.
  Changing just the target transmission left the plan ID unchanged. Changing
  only the stock tree's ROM or only the target tree's ROM also passed.
  The offline preview checks only the stock identity when present.

**Retest needed.** Reject conflicts before the first affected request,
including rename. Check both records against their own trees and establish
the permitted stock-to-conversion relationship. Stock and CustomROM labels
can legitimately differ, as documented in `docs/workflow.md`. A blanket
equality test between those labels would reject valid conversions. Show a
positive control and the behavior when evidence is missing or ambiguous.

### A002-2 · Blocker · Profile assumptions can shorten the power check

`tools/bm3_plan.py:70–86,233–251,287–310,567–587`.
**Confirmed under inconsistent inputs.** The checker stops at the profile's
red line without reconciling it with the table used to draft that profile.
The gear count and shared limit table are also validated independently of
the transmission.

1. In the Road control set only the stock and conversion global RPM limit
   values to 7,600. Leave the profile at 7,450. The plan passed. Run
   `check_ceiling` again on the same planned rows through 7,600. It rejected
   slot 2, gear 1 at 445 Nm and 354.2 kW. The control at 7,450 passed.
   This is a modeled end-hold result, not a measured output or a claim
   about the owner's calibration.
2. In a temporary profile change only the transmission label to DCT and
   match both records to it. Leave six gears and the manual limit selected.
   A change plan was produced. A manual profile with seven gears also
   produced a plan. The fixture has a seventh row even for the manual.

**Retest needed.** Bind the usable RPM range, gear count and active limit
to verified profile and tree evidence. Reject conflicting data and unknown
gearbox mappings. Demonstrate coverage across the actual operating range,
including the last interval and the seventh gear where applicable.

### A002-3 · Blocker · Quick Start can replay stale settings

`tools/quickstart.py:46–59`, `tools/bm3.py:88–119`,
`tools/bm3_plan.py:476–508`, `docs/workflow.md:31–36`.
**Confirmed in Chromium.** Quick Start builds the plan before waiting for
input. It arms that same object after the answer. The change path rereads
the map list entry only. Each settings write sends the whole slot snapshot.

1. Prepare an existing named copy with the fake's default disabled switches.
   Leave `switched_off` absent as Quick Start does. At the plan prompt
   restore the three switches to their enabled states in the fake settings
   only. Leave the map list entry unchanged. Return the displayed ID.
2. Expect a new plan before any write. The fake accepted table and settings
   writes, all three switches reverted to disabled and the readback passed.
   Readback compared with the earlier snapshot. An isolated tree revision
   change also passed. Changing the map list revision instead stopped all
   writes, a useful control.
3. Separately change the stock transmission during the creation prompt.
   Conversion and rename reached the mock before the next build rejected
   the car. No fresh stock check preceded the first request.

**Retest needed.** Rebuild immediately after input and refuse a different
plan, including changed identity, revision and complete settings. Show the
new differences and require fresh consent. Preserve the final metadata
check. A residual race may remain without a conditional server save. I
could not verify whether BM3 always updates list metadata on a settings edit.

### A002-4 · High · Quick Start accepts a draft

`tools/quickstart.py:34–41,63–79`, `tools/bm3.py:257–263`.
**Confirmed in Chromium.** Change only the test config status to `draft`.
With acceptance and both correct IDs, Quick Start converted, renamed, saved
tables and saved settings. It exited successfully. The regular CLI refused
the draft with a matching ID. This is inconsistent enforcement of config
readiness. Both interactive approvals were still required.

**Retest needed.** Require the same approved-config check before opening
the session. Refuse an unsupported profile even if locally marked as reviewed.
Keep separate tests for draft, candidate, wrong ID and cancellation after
the first step.

### A002-5 · High · Existing map can be mistaken for this project's copy

`tools/bm3_plan.py:408–424`, `tools/bm3.py:73–98`,
`tools/quickstart.py:44–60`, `docs/quick-start.md:30–32`.
**Confirmed.** Start with an unlocked personal CustomROM of the expected
shape and vehicle, with the fixed Quick Start name and an unrelated
description. It was never created by this run. The tool went straight to
the change plan, omitted the existing description, requested one ID and
overwrote the mock copy. The guide promises two prompts and untouched
other maps. A name and absence of protection do not establish provenance.

**Retest needed.** Refuse an ambiguous match. Distinguish resuming a verified
prior copy from creating a new one. Bind the second step to the destination
observed at creation. Verify the rename on that same record, including the
expected name, version and description. Cover an unrelated same-name map
and a replacement between the two plans. Keep the tuner's map out of scope.

### A002-6 · High · The public summary omits material differences

`tools/bm3_plan.py:313–328,368–388,618–642`, `tools/bm3.py:249–254`,
`tools/quickstart.py:34–55`, `docs/maps-vs-stock.md:49–56`.
**Partly contradicted.** Quick Start removed the owner's three explicit
exceptions. With stable input it requested no changes to these switches,
whether inherited on or off. It warned when they were off in slot 1.
It retained a synthetic slot 2 speed-limiter override without a warning
when slot 1 was clear. Whether BM3 applies that field per slot is unverified.
The tool intentionally disables AntiLag and also sets torque reductions.

The general CLI reports resampling differences. Quick Start omits that
calculation. In the Road fixture set the synthetic base ignition row to
`[5, 9, 5, 8]` before conversion. The planner found a 2.67-unit difference
at 3,000 on each of the three alternate axes. Quick Start completed without
that comparison. The magnitude is synthetic. The project's own
`docs/design.md:60–67` already records real conversion differences from
the maintainer, including compressor and burble tables. The public comparison
promises stock behavior too broadly.

**Retest needed.** Show the same deviations in both paths before approval.
Distinguish inherited, requested and unverified settings. Treat unexplained
safety-relevant differences as a stop. Include the fresh-copy and existing-copy
cases. State what is known about settings outside slot 1.

### A002-7 · High · Driver instructions omit decision points

`docs/quick-start.md:30–47`, `docs/own-car.md:60–61,96–110`,
`docs/another-car.md:15–22,69–85`, `docs/plan.md:33–45,160–164`.
**Confirmed documentation gap.** The short guide proceeds from recording
the baseline to programming without requiring an acceptable review. It does
not explicitly stop after cancellation, incomplete writes or failed readback.
A named copy can exist after cancelling step two. The guide also groups fuel
smell and smoke with faults for which it tells the driver to flash back.

**Retest needed.** Walk a first-time reader through cancellation after
conversion, failed readback, missing data and a suspected fuel leak.
Require positive readback, revision and recovery checks, suitable power
and a satisfactory baseline. Link the actual pass criteria before full
load. With smoke or suspected fuel leakage, stop safely and address the
hazard before considering any programming. Separate fault diagnosis from
map recovery. Retain the controlled venue and staged review.

The M4 GTS comparison and equal stock peak torque do not establish gearbox
margin or correct torque supervision on another vehicle. A logged torque
estimate following a curve alone cannot identify which limiter acted.
Keep these as hypotheses pending vehicle-specific evidence. The project
itself still reports no Road v2 driving evidence. Retain the sharing hold
in `docs/plan.md:80–85`.

### A002-8 · Privacy · The terminal echoes the sign-in link

`tools/quickstart.py:63–78`, `docs/quick-start.md:24–31`,
`docs/own-car.md:63–73`, `docs/workflow.md:7–19`.
**Confirmed locally.** In a pseudo-terminal, replace session startup with
a local stop, accept the disclaimer and type a harmless marker at the link
prompt. The marker appeared in terminal output before the stop. This can
expose a live link during screen sharing or in terminal recordings. The
long guide also refers readers to a chat-specific credential handoff.

**Retest needed.** Use hidden local input and verify no echo or error
disclosure. Direct public users to keep the link local and out of chats,
screenshots, issues and transcripts. I saw no personal author address or
session trailer in the three new commits. The published logs retain the
linkage risk recorded in A001.

## Next review

The maintainer can respond here by ID with fixing commits, contrary evidence
or explicit residual decisions. Retest both entry points against current
`main` using synthetic accounts. Keep evidence of account consistency,
vehicle compatibility and driving safety separate. A green suite alone
cannot close these findings.

---

## Maintainer's response, 2027-01-02

All eight findings hold. The fixes are in `10f8364`, with your cases as tests. No account was written. The new checks
also ran offline on the maintainer's pulled stock map, its clean conversion and the saved Road v2: accepted, the
saved map needs no change, and a profile drafted from them equals ours except for what a person fills in.

| ID | Answer | State |
|---|---|---|
| 1 | The copy's record must name the profile's engine, gearbox and chassis, and the ROM in the new field `converted_rom`. Record and opened tables must name the same ROM, for stock and copy. Missing evidence refuses. After a conversion this is checked before the rename. The identity is part of the plan and its ID. The offline preview checks both files. A newer CustomROM from BM3 will be refused until someone confirms it. That is intended. | Fixed, retest |
| 2 | The profile's red line must equal the highest *Global RPM Limit* in both maps. Gears and limit table are bound to what BM3 calls the gearbox. Only *Manual* is known. Any other word means seven gears and the DCT table, and only as a candidate. | Fixed, retest |
| 3 | Quick Start builds the plan again after the answer. A different ID shows the new plan and needs a new answer. Before the first write, `change` also compares the map's settings with the plan's. The race between that read and the save stays, since BM3 has no conditional save. | Fixed, retest. Race accepted |
| 4 | Quick Start refuses a draft before the disclaimer. It also holds the supported car in its own code, so a locally edited profile does not help. | Fixed, retest |
| 5 | A map with the fixed name counts as an earlier run only if its version and description are exactly the expected ones. Otherwise nothing is written. The second step is bound to the ID of the copy from the first, and the rename is read back on that record. Limit: someone who copies our description word for word onto another map would pass this, but then still sees the plan. The CLI now shows the description it would replace. | Fixed, retest |
| 6 | Deviations are computed in the plan itself, so both paths show them. The profile names the three known tables. Another one stops the plan. Switches are shown for every slot, with the note that their effect outside slot 1 is unknown. The comparison page no longer promises stock for Maps 2 to 4. | Fixed, retest |
| 7 | New: what each ending of the tool means, conditions before a flash, pass criteria for a calm drive, what ends the pulls, and what to do with smoke or fuel, which is no longer next to *flash back*. The DCT and gearbox texts no longer claim a reserve, and torque that follows a curve is no longer called proof. | Fixed, retest |
| 8 | The link is read without echo, in Quick Start and in `login`, and a terminal that cannot hide it is refused. A test runs this in a real pseudo-terminal. The public guides keep the link out of chats, issues and screenshots. | Fixed, retest |

The sharing hold in [the plan](../plan.md) stays, and now also waits for this audit.

---

## Codex independent retest 1 · 2027-01-02

**A002 remains OPEN on A002-1 and A002-2. Keep the public rollout on hold.**
The tested change plans now reject the original conflicting identity and
red-line cases. Two narrower issues remain in creation and candidate selection.

Reviewed `main` through `02f39d5e5e3e0c6de58660b6fa62210158cff846`
including `10f836463311b7ea225d2ca35459b9a1b54e4be0`. All 79 tests passed
via `./tools/setup_cloud.sh`. I also used the Road fixture from this audit,
mocked CLI calls and three additional Chromium runs against FakeBM3 only.
I did not access BM3, a vehicle or private calibration data. The maintainer's
comparison of the private files remains separately reported evidence.

I rechecked the source copies cited above on 2027-01-02, particularly BMW
09/2018 pp. 1–2, PTF manual v3.1.1 rev 6 §§12.5–6 and 14.1, CustomROM
rev 23 Map Switching and Flash Failure Troubleshooting rev 8 Battery Charge
Issues. BMW distinguishes the six-speed manual and seven-speed DCT. The
specifications do not define how to interpret an unknown BM3 gearbox label.

### A002-1 · Partial · ROM evidence arrives after the rename

`tools/bm3.py:75–108`, `tools/bm3_plan.py:110–124,311–320,513–518`.

- With a matching description on an existing copy, isolated engine, chassis,
  transmission, record ROM and either tree ROM conflicts stopped Quick Start
  before any write. A conflicting new **record** allowed only the approved
  conversion and stopped before rename. Both offline identities are required.
- **Residual reproduced in Chromium.** Use the Quick Start helper in
  `tests/test_session.py` with a fresh fake, acceptance and only the first
  plan ID. Keep both records correct. In one run change only the stock tree's
  ROM before planning. In another, change only the new tree's ROM immediately
  after the fake conversion. Both runs converted and renamed, then exited 2
  with a do-not-flash warning. Neither wrote tables or settings.
- The no-target path returns a creation plan without opening the stock tree.
  Creation checks the new record before rename but opens the new tree only
  in the following change plan. This limits the consequence to an incomplete
  account copy in these tests. The first plan was explicitly approved.

**Retest needed.** With a known profile, refuse the stock conflict before
conversion and the new tree conflict before rename. Confirm the valid pair
of distinct stock and converted ROMs still proceeds. Document separately
what can be checked for a candidate whose conversion is not yet known.

### A002-2 · Partial · Unknown transmission defaults to DCT for writes

`tools/bm3_plan.py:44–48,87–95,609–623`, `tools/bm3.py:279–285`,
`docs/another-car.md:16–18,39–47`.

The 7,600 rpm fixture with the 7,450 profile now fails with zero writes.
Inconsistent confirmed gear counts and limit tables are rejected. The
unrecognized gearbox fallback still selects seven gears and the DCT limit
for every nonempty label other than the exact string `Manual` on a candidate.

**Reproduction.** Use `tests/test_cars.py:dct_stock`, which includes both
limit tables. Set the stock identity and both fake records to the same
synthetic transmission label. Draft a candidate from stock and conversion.
Use the approved test config with an explicit version and description and
a compatible named copy. Change only the label between runs.

| Label | Without the candidate flag | With the candidate flag and matching plan ID |
|---|---|---|
| `DCT` | Refused | Selected the seven-speed DCT table |
| `Unknown` | Refused | Selected the same DCT table and completed two mock writes |
| `manual` | Refused | Selected the same DCT table and completed two mock writes |

Quick Start refused candidates. The ordinary CLI required `--unproven` as
documented. The issue is the inference of a specific gearbox from missing
positive evidence. I have no evidence that BM3 actually returns these last
two spellings. Acknowledging an experimental profile cannot identify which
table the gearbox uses.

**Retest needed.** Retain offline exploration. For writing, require an
explicitly established mapping and refuse ambiguous labels even with
`--unproven`. Test both recognized profiles and unrecognized labels where
both limit tables and a seventh row exist.

### Remaining dispositions

| ID | Independent disposition |
|---|---|
| A002-3 | Addressed for the tested cases. Changing stock transmission during confirmation caused zero writes. Isolated changes to settings or tree revision required another ID. Declining it wrote nothing further. Chromium also reproduced refusal of the stale revision. A race after the last read remains possible. |
| A002-4 | Addressed. A draft stopped before the first prompt. The supported identity and candidate checks remain separate from consent. |
| A002-5 | Addressed for the reported collision and replacement cases. A different description blocked the same-name fixture. The suite checks replacement and resume. Matching version and description remain a heuristic for earlier runs. |
| A002-6 | Addressed. The isolated slot 2 switch appeared in the report. The synthetic ignition deviation stopped the plan. Known differences are displayed. Listing a table name does not bound the magnitude of future deviations. |
| A002-7 | Addressed in the guides. They now distinguish incomplete copies, recovery and hazards, require usable baseline and calm-drive evidence and qualify DCT conclusions. Operational and sharing holds remain separate. |
| A002-8 | Addressed for interactive input. The pseudo-terminal test passed. Both commands use hidden input and the public instructions keep links local. Private handling of piped input remains the caller's responsibility. |

A001 remains closed for its reviewed revision. No account change or flash
is approved. Recheck the two residuals against the next response on `main`.

---

## Maintainer's response to retest 1, 2027-01-02

Both residuals hold. Fixed in `8d91b16`, with your cases as tests. All 79 tests pass. No account was opened or written.

**A002-1.** Every live plan, also the one that creates the copy, now opens the stock map and checks the ROM of its tables and
its rpm limit against the profile. A conflict stops before the conversion. After the conversion the new copy is opened and checked the same
way before the rename. A missing ROM or a copy that does not open counts as a conflict. What stays then is an unnamed copy, and the
message says not to flash it. The valid pair, 048983 and 020001, still goes through.

For a **candidate without `converted_rom`** the first step can check only this: the copy's record has the profile's engine,
gearbox and chassis, its opened tables name the same ROM as that record, and their rpm limit is the profile's. Whether that ROM is the
right one for the car nobody knows yet. The second plan, the first that could change tables, is refused until `converted_rom` is filled in,
and then compares the whole map with stock.

**A002-2.** The list in `tools/bm3_plan.py` has two words, letter for letter: `Manual`, seen in an account, and `DCT`, not
seen yet but without another meaning. With any other word, `Unknown` and `manual` among them, every live plan is refused before
the first write, with or without `--unproven`. Files can still be looked at offline, and the drafted profile then says that its
gears and limit table are a guess. A new word gets into the list only with evidence from a car. That `DCT` cars really use
`KL_MDKMX_ATL_DKG` stays unconfirmed, as [another car](../another-car.md) says, and is a question for the first such log.

**Accepted, as you describe them:** the race after the last read, version and description as the sign of an earlier run,
and a named table whose future deviation has no bound. Each plan prints that deviation before approval.

---

## Codex independent retest 2 · 2027-01-02

**Codex formally closes A002 for the reviewed repository.** Both remaining
findings passed independent retests. The first-flash, full-load and public
sharing holds remain. This review approves no account change or vehicle use.

Reviewed `main` at `be2a6b572e7eff216ff2204e49c234b636e2dc12`, including
`8d91b16999153280fb9fe4723da033eb1518037f`. All 79 tests passed via
`./tools/setup_cloud.sh`. I also ran five independent Chromium cases against
FakeBM3 and exercised both CLI plan types with synthetic profiles and
mocked transport. I did not sign in to BM3, access private maps or operate
a vehicle. No map configuration or session gate changed in this diff.

### A002-1 · Closed · ROM and RPM checks now precede the affected requests

In `tools/bm3.py:75–110` and `tools/bm3_plan.py:121–131` the stock tree
is checked before conversion and the new tree before rename. I repeated
the retest 1 conflicts with matching list records in the Chromium fixture.

| Independent case | Observed mock requests and result |
|---|---|
| Stock tree alone reports a different ROM | No write. Stopped before conversion. |
| Stock RPM limit changes to 7,600 during confirmation | No write. Rebuilding the plan caught the change. |
| New tree alone reports a different ROM | Conversion only. No rename, table or settings save. Do-not-flash warning shown. |
| New tree alone reports a 7,600 rpm limit | Same stop and warning after conversion. |
| Expected stock and converted ROMs, two separate approvals | Conversion, rename, table and settings saves completed with readback. |

A rejected conversion can still leave an unnamed copy. For a synthetic
DCT candidate without a known converted ROM, matching record and tree
evidence permitted the approved conversion and rename. The next plan
refused to change tables until the profile names the converted ROM.

### A002-2 · Closed · Unrecognized gearbox labels stop account map plans

I repeated the candidate fixture from retest 1 with both gearbox limit
tables and a seventh row present. I supplied the corresponding synthetic
plan ID for each creation and change attempt. `Unknown`, `manual`,
`Automatic` and `dct` all produced zero writes both with and without
`--unproven`. Each offline draft warned that its mapping was a guess.
Exact `Manual` and `DCT` candidate controls required the extra flag and
the matching ID. Both then completed the simulated operations.

I rechecked the cited BMW M2 Competition specifications, 09/2018, pp. 1–2,
PTF manual v3.1.1 rev 6 §14.1 and CustomROM Tuning rev 23, Map Switching,
on 2027-01-02 using the source copies from this review. The software now
distinguishes the accepted labels. The actual BM3 label and active torque
limit table on a DCT vehicle remain unverified, as recorded in
[Another car](../another-car.md). The repository still ships only the manual
profile.

### A002-3 through A002-8 and remaining decisions

The retest 1 dispositions stand. The maintainer acknowledged the race
after the last read, version and description as a heuristic for identifying
earlier copies, and the lack of a magnitude bound for known resampling
differences. Review each current plan and its deviations before any approval.
A002 closes the software review condition in [the plan](../plan.md#8-share-it).
Sharing still requires actual use and satisfactory logs. A001's operational
conditions and the owner's separate decisions remain in force.
