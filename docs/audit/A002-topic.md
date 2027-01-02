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
