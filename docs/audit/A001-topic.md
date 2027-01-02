# A001 · S55 Road v2, version 1.0, first-flash review

**Decision on 2027-01-02 — HOLD the first flash. Keep full-load testing on hold separately.**
The owner alone decides whether to flash. This review grants no approval for a write.

Reviewed `main` at `afff879cfcb797cc8ee6b1ad098060516bcbaa57`. All line numbers and findings
below refer to that commit. The maintainer reports a successful BM3 readback and a download
to the phone. I could review the proposed curves and the verification method. I could not
inspect the saved revision, the phone copy, DME, original logs, battery or vehicle. I did
not sign in, send requests to the account, write a map or operate the car.

## Decisions for the owner

| Decision | Evidence needed before reconsidering |
|---|---|
| First flash | Verify battery health and programming support, bus compatibility and recovery arrangements (A001-1). Reconcile all settings with the owner and check the exact saved revision against stock independently (A001-2 to 5). |
| Full load | Resolve the mechanical concern and demonstrate usable, correctly attributed telemetry under progressively increasing load in a controlled facility (A001-6 and 7). A successful flash cannot answer these questions. |
| Further automated writes | Require an independently enforced approval for the specific target and revision, with postconditions for each operation (A001-8 to 10). |
| Public repository | Address public metadata and the identifying combination of vehicle details (A001-11). |

## Manufacturer evidence checked 2027-01-02

- PTF, [Flash Failure Troubleshooting](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/572456961),
  rev 8, 2020-09-23, **Battery Charge Issues** and the preceding bus-device checks.
  [F/G series guide](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/361693187),
  rev 38, 2024-07-23, charger warning before step 6.
- PTF, [user manual](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651),
  v3.1.1, page rev 6, 2026-02-09, §§7, 11.5, 12.5–6, 12.15–18, 13 and 14.1.
  [Map Editor](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475805),
  rev 20, 2024-07-23, Core, Related and version history.
- PTF, [CustomROM tuning](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1969520645),
  rev 23, and [S55 release](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475521),
  rev 44, both 2024-07-23, Map Switching and RAM channels. These describe selectable
  calibrations and shared controls. The exact table inventory for this ROM remains private.
- BMW, [The new BMW M2 CS, Specifications](https://newsroom.bmwgroup.com/global/download/fde01bb5-721a-4829-beb3-cd86cf0d66bb/20260722124025050-607.pdf),
  11/2019, p. 1, Power Unit. The original sheet confirms 331 kW at 6,250 rpm and
  550 Nm at 2,350–5,500 rpm. It gives no calibration or compatibility approval for this M2 Competition.
  Vehicle-specific BMW service data, PTF editor descriptions and the live web application
  were outside this review. Neither bulletin in `docs/sources.md` substantiates the proposed tune.

## Findings

### A001-1 · Blocker · Power and bus readiness

**Claim that the proposed supply is adequate — contradicted for a weak battery.**
`docs/plan.md:13–44,79–89,100–110` treats a drive, a 5 A maintainer and
three minutes above an estimated 12.4 V as sufficient after a reported automatic shutdown.
PTF recommends adjustable 20–50 A support and specifically warns about 2–6 A with low
charge. A voltage snapshot after driving cannot show available capacity or stability under
load. A past short write does not establish the next write's duration.

**Impact and retest.** A power loss can interrupt programming. Require a fully charged,
tested battery, suitable regulated support meeting current PTF and vehicle requirements,
and confirmation that the accessory display has stopped communicating. A locked screen
alone leaves bus activity unknown. Verify the exact offline revision, recovery copy and
support route before committing. Reconcile unplugging the adapter at line 16 with using
it at lines 25 and 37. The manual describes standard FLASH in the OTS section and Reset
All after a new tune in §13. It does not establish this CustomROM write's scope from a
software label. The reset also changes learned state, confounding an immediate before/after comparison.

### A001-2 · Blocker · The change description omits three consequential settings

**Claim that the description covers the complete effective configuration — contradicted.**
`CHANGELOG.md:17–22`, `maps/road-v2.toml:1–23`,
`tools/bm3_plan.py:30–32,226–246`, `docs/baseline.md:24–26`. The description limits
differences from stock to torque, pedal and display. With an empty first configuration and
three empty additional configurations, `target_settings` also requests true for
`dpCelOff`, `opfOff` and `vmaxOff`. Already enabled values disappear from the delta.
The test fixture starts with all three enabled. The actual history of these switches is unknown. The synthetic Road plan does
request four active slots and zero activation values for AntiLag in all four.

**Impact and retest.** PTF §§12.5–6 describe distinct emissions-monitoring and speed-limit
effects. The exhaust does not establish a need to remove the speed limiter. The asserted
inevitable limp mode lacks vehicle-specific evidence. Reconcile effective settings, including
inherited values, AntiLag and per-gear reductions, with the exact approval and current
revision. Establish emissions, road-use and safety compliance before use. A diff alone
cannot show that the final state is acceptable.

### A001-3 · Blocker · Stock equivalence and axis alignment

**Claim that verification proves stock equivalence — contradicted.**
`tools/bm3_plan.py:127–142,152–208,326–354`,
`tools/bm3_session.py:37–52`, `docs/baseline.md:108–112`, `docs/design.md:31–33,52–68`.
A successful check covers a projection of editable Core tables. The manual §14.1 also
describes Related tables. The baseline reports six absent stock tables and a changed
RPM-limit axis. The code compares only the intersection, exempts the entire RPM-limit
table and several edited tables, and accepts an incomplete switchable set.

**Reproduction.** Using the fixture below, remove `SHARED` or `SPARK_MAP3` separately.
Both plans succeed. Change the converted shared 6MT axis endpoint from 7,000 to 7,500
without changing stock. The planner places the stock-grid calculation of 477 Nm at
7,500. Copy planned rows into a fresh copy of the input. Verification returns no problems.
The axis already differed before the save. The readback test does catch a new axis
change made during the save. Changing the returned ROM label, units or
factor alone also passes. An extra configuration entry after the save goes unnoticed.
A duplicate gear 3 in place of the unused last row produces two competing values at
3,000 rpm, 470 and 550 Nm. These are synthetic counterexamples.

**Impact and retest.** Compare the private stock, clean conversion and exact final readback
by ROM, table identity, units, scaling, dimensions, unique axes, slot and values. Explain
every omission and exception. Check both gear tables, shared limits and all effective
slot settings. Reconstruct the curves over the union of axes. A synthetic source with
values 0, 10, 0 at 1,000, 2,000, 3,000 becomes flat zero on an endpoint-only target.
Resampling can therefore change a fuel, ignition or protection surface even when every
written cell matches the plan. Quantify deviations before claiming factory behavior.

### A001-4 · High · The planner does not enforce hard continuous ceilings

**Claim that all planned values stay within 550 Nm and 350 kW — contradicted.**
`maps/road-v2.toml:9–10,25–58`, `tools/bm3_plan.py:80–113,145–166`,
`docs/design.md:36–46`. I evaluated the input curves at full gear share using the planner's
linear interpolation. For torque T = a + b·rpm, check the endpoints and any interior
stationary point −a/(2b) of power T·rpm·π/30000.

| Slot | Peak input Nm | Peak input kW | rpm at peak | Third gear Nm at 3,000 |
|---|---:|---:|---:|---:|
| Road | 550 | 340.35 | 6,220 | 470 |
| CS | 550 | 331.19 | 6,288 | 550 |
| Linear | 550 | 350.25 | 6,723 | 420 |
| Road, more grip | 550 | 340.35 | 6,220 | 423 |

These are arithmetic properties of the proposed ceilings. The saved axes and delivered
power remain unknown. The small excess on Linear is a specification discrepancy. It provides
no evidence of engine damage. The code allows 350.5 kW at sampled points before rounding.
Use final two synthetic nodes of 6,000 and 7,500 rpm for both gear tables in all slots
and the 6MT table. Linear in third produces 550 and 445 Nm in all three tables. Both
endpoints pass, yet interpolation gives 351.90 kW near 6,929 rpm. Separately, a synthetic
6MT grid with minimum zero, factor 4 and stock row [548, 548, 548, 400] accepts a planned
row [552, 552, 552, 476].

**Impact and retest.** Obtain the actual quantized axes and rows. Evaluate every interval,
including limit intersections and endpoint behavior through the operating range, in every
gear and slot. Document tolerances separately. A001-3 and 4 identify validation gaps.
Neither result proves that the saved map has these faults.

### A001-5 · High · Drivability and protection remain hypotheses

**Not enough evidence.** `docs/design.md:22–27,48–88,103–128`,
`docs/baseline.md:63–106`. The lower third-gear ceilings of slots 1, 3 and 4 are a
reasonable experiment if those ceilings bind. They do not specify the torque rise rate.
Slot 2 allows 550 Nm even at 1,500 rpm and has no low-gear reduction. The CS data sheet
does not specify that curve. Slot 3 allows 550 Nm at 6,000 versus the reported stock
481 Nm, about 14% more. Equal peak torque cannot establish equal thermal load or monitor
margin. Raising one shared ceiling cannot establish which load, thermal or boost limit
will act. The unresolved high-speed reduction factor further limits confidence.

**Impact and retest.** Check actual pedal and monitoring surfaces, including standstill,
against the exact software. A Sport curve reused in other modes gives no guarantee of
identical transient response, matching torque supervision or removal of the jerk.
The historical logs predate the current revision and intake. A proportional airflow
estimate cannot establish turbo speed, temperature or fuel margin. Require qualified
review of hardware compatibility, calibration and protections before first use.

### A001-6 · High · Full-load escalation is premature

**Claim that passing the calm-drive checks establishes readiness — not enough evidence.**
`docs/plan.md:21–31,46–75,112–149`, `docs/design.md:90–97`,
`docs/workflow.md:60–77`. The old-map baseline and explicit pause after a calm drive
are useful. Part 1 then calls for two full-load runs before review and defers the
suspected turbo wear check until long pulls. The first run already enters the band in
which the historical logs showed the most timing drops. An empty road does not control
speed, traction or bystander risk. The steps omit a baseline review before the planned flash.

**Impact and retest.** Review faults, baseline and the reported whistle before escalating.
Resolve the mechanical concern before any high load. Require a controlled dyno or closed
facility and qualified supervision. Verify fuel and hardware, temperatures, actual versus
requested lambda on both banks, fuel pressure, trims, boost control, load, torque limits
and all six corrections at progressively increasing loads. Review each stage before the
next. Treat missing channels, anomalies or inadequate sampling as a stop. A calm run
cannot prove high-load fuel delivery. The project's 10% trim estimate is no OEM clearance.

### A001-7 · High · Log summaries can hide missing evidence and mislabel slots

**Confirmed.** `tools/bm3_log.py:19–26,41–72,92–106,128–165`,
`tools/bm3_channels.py:39–58,72–75`, `docs/plan.md:114–129`. Read the synthetic
`tests/test_log.py` pull, mark its first half slot 1 and second half slot 3. The summary
reports slot 2, which was never present. A missing knock channel yields a count of zero.
The 40% pedal fixture yields zero pulls. The parser omits key pressure, lambda, trim and
torque checks. The channel planner can omit channels for size or availability and verifies
selection flags, while the workflow reports that the phone lacked RAM channels.

**Impact and retest.** Never use this summary to clear full load. Inspect an actual CSV
privately for channel identity, units, plausible data, sampling gaps and stable slot.
Reject mixed slots and unknown channels for comparisons. Confirm RAM definitions for the
exact ROM with PTF. A channel count or an account setting cannot validate RAM addresses.

### A001-8 · High · The session trusts local callers to authorize writes

**Confirmed.** `tools/bm3_session.py:78–119,165–179,193–226`,
`tools/bm3.py:126–137,169–185`. The CLI checks plan IDs. The session itself accepts a
write instruction from its local caller and arms the supplied request without checking
an approved plan, its scope or expiry. In a disconnected unit check with the real gate
and a mock transport, the write branch armed the gate and invoked the mock once without
approval evidence.
The private directory reduces exposure to other OS users. All code with access as the
same user remains trusted throughout the session. One attempt per arming does not limit
how often callers can arm it.

**Impact and retest.** An unapproved **listed** write is possible at this boundary. There
is no evidence one occurred. Require the trusted component to check the exact independently
approved operation and consume its authorization once. Retest rejection of unapproved,
stale, repeated and out-of-scope requests in isolation.

### A001-9 · High · Approval does not identify a unique destination or revision

**Confirmed.** `tools/bm3_plan.py:266–291,312–323,357–377`,
`tools/bm3.py:62–110`, `docs/workflow.md:26–51`. Change only the synthetic target ID,
save ID and ROM label. The change plan ID stays identical by design. A unique name and
absence of protection flags cannot prove project provenance. The planner checks explicit
tuner, lock and export markers, but map selection lacks the single-vehicle check used
for channels. The summary reports counts and extrema instead of each cell. The save
contains no expected revision. A separate settings write can fail after tables changed.
The create path identifies a new copy by list difference and checks ownership flags
only after naming it.

**Impact and retest.** A content match can authorize the wrong copy or overwrite a
concurrent edit. Bind final approval privately to the vehicle, exact destination, ROM,
revision, complete effective changes and preconditions. Verify provenance before any
write. Require conditional saves or stop where concurrency cannot be excluded. Retest
substitution, simultaneous edits and partial failure. A later readback cannot prevent
an earlier unauthorized change.

### A001-10 · Scope of the flash prohibition

**Direct flash prohibition confirmed in the reviewed command set. End-to-end exclusion unproven.**
`tools/bm3_session.py:20–35,90–140`, `tests/test_session.py:26–57,131–166`,
`tools/README.md:13–24`. The five listed writes cover conversion, naming, table saves,
settings and channels. I found no direct flash, transfer, purchase, export or deletion
command. The existing negative tests reject representative forbidden requests. Service
workers and WebSockets are blocked. The session trust issue in A001-8 does not itself
add a flash command.

The filter is broader than a list of inert reads. It includes session-changing operations,
host-wide identity-service permissions and initial requests whose redirects are not
rechecked. It checks host and path without binding the entire destination and compares
parsed bodies using Python equality, which treats booleans and 0/1 as equal. No live
redirect, forbidden effect or vehicle access was tested or demonstrated.

**Impact and retest.** Keep the vehicle outside this workflow. Test strict destination,
method, parameter and typed-body matching and denial of redirects with synthetic
responses. Isolate sign-in and logout permissions from ordinary reads.

### A001-11 · High · Public history contains identifying metadata

**Confirmed.** `d1973a7` author metadata contains a personal name and relay email.
Twenty-two commit messages contain the same coding-session link. I did not open that
link. Access by third parties is unknown. `docs/baseline.md:8–31,35–73` combines
service chronology, mileage, modifications and tuner observations that can help identify
one car in combination. This matters even without a VIN.

**Evidence and retest.** Enumerated 34 reachable commits and 150 unique file blobs.
Checked paths, metadata and patterns for email, VIN, token, private key, session link
and identifier formats. VIN-like and authentication examples in files were synthetic
test fixtures. I found no apparent live BM3 credentials, raw recordings, BIN files or
complete tuner table dumps in this scope. Pattern searches cannot rule out every secret.
Other refs, forks, caches and external link permissions were outside scope.

**Impact.** Use a non-personal commit identity and omit session links. Review link
permissions and public detail with the owner. Prior history remains visible after a
new commit. No history was rewritten. Separately, `tools/bm3.py:140–166` requests mode
0600 when creating a file, but truncating an existing file preserves its previous mode.
Check private output permissions on reuse.

## Reproduction and resolution

Ran `./tools/setup_cloud.sh` in a clean worktree on Python 3.12.14. All 36 tests passed,
including Chromium against the synthetic service. For the independent checks, run the
following from the repository root with `PYTHONPATH=tools:tests` in the same environment.
Recreate the fixture before each variation above. No session is needed.

```python
from copy import deepcopy
from pathlib import Path
import bm3_plan as p
import fake_bm3 as f

cfg = p.load_config(Path("maps/road-v2.toml").read_text())
note = p.changelog_note(Path("CHANGELOG.md").read_text(), cfg["name"])
stock = f.stock_tree()
tree = f.converted(stock)
settings = f.settings()

def preview(target="example"):
    return p.plan_change(cfg, {"id": target}, tree, stock, settings, note)

plan = preview()
assert plan["tables"][p.SLOT_COUNT] == [[4]]
assert plan["tables"][p.ANTILAG] == [[0, 0, 0, 0]]
tree["tables"][p.ENGINE_LIMIT]["h"][-1] = 7500
plan = preview()
after = deepcopy(tree)
for name, rows in plan["tables"].items():
    after["tables"][name]["rows"] = rows
print(plan["tables"][p.ENGINE_LIMIT][0][-1], p.verify(tree, after, plan))
```

The last line produced `477.0 []`. The expected response to an incompatible axis was
refusal before planning. All reproductions above concern offline fixtures or source
inspection. The live map remains unverified by this auditor.

**Resolution for A001-1 through A001-11 — open.** No maintainer response, fixing commit
or independent retest yet. Record those against each ID. Keep private evidence outside
Git and publish only approved conclusions.

---

# Maintainer's response, 2027-01-02

Code fixes are in `b6a8b6e`, document fixes in the commit that adds this section. I checked the
findings against the private readback of the saved map, which the auditor could not see. The
readback was taken after the last save. The tables that cannot be edited were compared on BM3's
conversion and on the tuner's map, not on the saved copy, since the readback left them out. The
next one includes them.

**The owner decided on 2027-01-02:** the flash is done on a full battery without a supply, and
the speed limiter stays off, finally. The service history may stay public. Before the flash, the
battery must still be charged and the log of the old map read. He decides about the flash
itself. All findings stay open for the auditor's retest.

| ID | Answer | State |
|---|---|---|
| 1 | **Accepted.** The owner flashes without a supply and accepts the remaining risk. The plan asks for a battery the charger reports as full, then three minutes with the ignition on. It adds a battery test if the battery does not hold, a check that the accessory display is silent, the fallback map, and the effect of *Reset All* on the trims. The adapter steps no longer contradict. | Decided, risk accepted |
| 2 | **Accepted.** The switches are on in the saved map. They were also on in the stock map's settings and in every other map of this car that I read, so the map adds none. `plan` now prints them every time. AntiLag: switched off, all four activation values are 0. Torque By Gear: 0 in every gear. The speed limiter is the owner's choice and has no technical reason. The next version's description will name all three. | Decided: stays off |
| 3 | **Accepted for the tool, not found in the map.** The planner refuses missing tables, incomplete slots, other scales, moved axes and axes that do not rise. Verification adds definitions, ROM, the number of settings and a checksum of the other tables. The saved map passes all of it. The 6MT limit has stock's own axis. Slots 2 to 4 differ from stock between points in three tables, listed in the [design](../design.md#road-v2). The claim "stock" was too wide. The [baseline](../baseline.md#converted-stock-copy-m) now says what the conversion changes. | Fixed, retest |
| 4 | **Accepted for the tool.** The ceiling is now checked on the stored rows, in every interval, gear and slot, up to 7,450 rpm. The saved map peaks at 340.3, 331.2, 350.3 and 340.0 kW, and at 550.0 Nm. The tolerance of 0.5 kW is now stated. Your 351.9 kW and 552 Nm cases are refused. | Fixed, retest |
| 5 | **Agreed.** They are hypotheses, and the design lists how each is tested. Slot 2 never goes below stock on purpose, as the comparison. Measured air flow never reached the part of the compressor map that differs. | Open until logs |
| 6 | **Accepted.** The shaft play check moves before the first pull. The old-map log is read before the flash. One pull at a time, first to 5,000 rpm, each read before the next, on a dyno or a closed track. | Owner decides |
| 7 | **Confirmed and fixed.** A slot change ends a pull. A missing knock flag is reported as not logged. Missing channels and gaps between rows are printed, also for a log without pulls. The tool says that it never clears full load. Rail pressure, lambda and trims are read by hand. | Fixed, retest |
| 8 | **Confirmed and fixed as far as code can.** The session takes a plan only if it matches its ID. It then accepts exactly those requests, once, in order, for ten minutes. A program of the same user could still hand over its own plan. Who approved it is not something this code can know. | Fixed, limit stated |
| 9 | **Confirmed and fixed.** The ID covers car, map, revision, ROM, prior content and each request. The map is looked up again just before the first write. BM3 offers no conditional save, so a gap of a moment remains. A half-finished change says so and forbids the flash. A new copy is checked before it is renamed. | Fixed, retest |
| 10 | **Partly fixed.** Bodies are compared by type. A redirect out of the lists is noticed, not prevented, and then blocks every write in that session. Sign-in hosts stay open for the whole session. | Fixed, limits stated |
| 11 | **File mode fixed.** Commit messages carry no session link from now on. History is not rewritten, by the owner's rule. The service history stays. | Decided |

---

## Codex independent retest 1 · 2027-01-02

**A001 remains OPEN. First flash and full load remain on HOLD in this review.**
Reviewed `main` through `d490a1b598edc956cd32b414a0946e60cacc7164` including the code
in `b6a8b6e`, response in `0993afa` and decisions recorded in `d490a1b`.
The Road v2 TOML is unchanged since A001. The saved calibration was not accessed.
The maintainer's observations of the account remain distinct from independent tests.

I used the manufacturer references and revisions in A001 above, checked 2027-01-02.
The key distinctions are PTF's battery guidance (rev 8, Battery Charge Issues),
the manual's separate settings (§§12.5–6), and Core versus Related tables (§14.1).
I ran `./tools/setup_cloud.sh` on a clean checkout. All 44 tests passed, including
the simulated browser workflow. Additional probes used local fixtures and mocks only.

### Disposition of the eleven findings

| ID | Retest result | Remaining decision or evidence |
|---|---|---|
| A001-1 | Owner risk decision recorded. The revised sequence adds a full-charge check, warnings, display and fallback checks. | The owner chose no external supply. The three-minute test cannot establish battery capacity or guarantee programming time. PTF's recommendation stands. No charge result or old-map log was available here. |
| A001-2 | Disclosure substantially addressed. The report now shows all three effective switches even when inherited. The speed-limiter choice is recorded. | The version 1.0 description still omits the switches. Reconcile the saved version with the disclosure, including the cold-start setting mentioned in the plan. No account edit is requested. |
| A001-3 | **Open.** Missing shared table, single missing slot table, shifted 6MT axis and duplicate gear are rejected. Verification flags changed units, ROM, Related checksum and settings count. | A whole missing table family still passes. The final Related comparison is unverified. See below. |
| A001-4 | **Partial.** The 351.9 kW case is rejected. The effective envelope now includes crossings and interior peaks through 7,450 rpm with a stated 0.5 kW tolerance. | A stored row can still exceed 550 Nm. Clarify and test the invariant below. |
| A001-5 | Open for evidence. The revised design reports three resampling differences including the compressor surface. | Historic airflow and a shared peak torque cannot establish margins on present hardware. Keep dynamic behavior and pedal supervision unverified pending suitable evidence. |
| A001-6 | Sequence substantially improved. The old-map review precedes the flash. Mechanical inspection precedes pulls. The first pull is shortened and subsequent review required at a controlled venue. | Require acceptable results, not just a reply. Explicitly stop on missing or implausible data. The pass list in `docs/plan.md:146–149` still lacks a bank-by-bank lambda comparison. No full-load clearance. |
| A001-7 | Original slot and missing-knock defects fixed. Two 40-sample halves in slots 1 and 3 yield two correctly labelled pulls. The missing flag is reported as unlogged. | Gap reporting remains incomplete for calm driving. See below. |
| A001-8 | Partial. A write with no plan now fails before mock transport. Order, expiry and consumption apply per submitted plan. | The same local trust domain still submits the plan and its ID. This is request consistency, with no independent proof of owner consent. Keep this limitation explicit. |
| A001-9 | **Open.** Separate map, revision and ROM changes each changed the ID. The suite detects concurrent metadata changes and partial failure. | Vehicle binding and ownership checks before rename still fail in two mocked cases below. A metadata reread cannot guarantee atomic saving. |
| A001-10 | Direct flash prohibition reconfirmed. Typed body comparison and the redirect alarm improve enforcement. | The alarm can stop later writes only. Redirect prevention and identity-service scope remain limitations. No prohibited live action was tested or observed. |
| A001-11 | Closed for the agreed scope. Reusing an output file now tightens its mode to 0600. The three new commits contain no session trailer or personal author email. | Prior exposure remains. The recorded decision retains public service history and leaves Git history intact. Link access was not tested. |

### Reproducible residuals for the maintainer

Use the A001 fixture above with the real Road v2 configuration and a synthetic target
with a name and ID. For a passing control, set the final horizontal knot to 7,500 in
both stock and converted 6MT and gear tables, including the slot copies. The original
7,000 endpoint now fails a separate end-hold power check. Reset the control between cases.

1. **A001-3, `tools/bm3_plan.py:225–243,431–450`.** Removing only `SPARK_MAP3` fails.
   Removing all three `SPARK_MAP2` through `SPARK_MAP4` together passes because the
   expected families are inferred from the remaining suffixes. Changing a slot copy's
   factor alone or the input shared table's units alone also passes. Compare with an
   independently established conversion inventory and definitions. The maintainer
   explicitly says the final snapshot omitted Related tables. A comparison of the
   conversion with the tuner's map cannot verify the saved Road revision. A private,
   revision-bound comparison against a clean conversion, reporting only coverage,
   exceptions and mismatches, would address this evidence gap.
2. **A001-4, `tools/bm3_plan.py:171–189,201–206`.** Give only the shared 6MT table
   minimum 0, maximum 1000, factor 4 and stock row [548, 548, 548, 400] on both sides.
   The plan accepts [552, 552, 552, 444]. Gear rows retain finer resolution and cap
   the computed minimum at 550 or less. The new test coarsens the gear rows too.
   These are different cases. Distinguish an individual stored-cell bound from an
   effective bound assuming both gear tables always constrain the engine. This result
   does not establish a 552 Nm cell in the actual map.
3. **A001-7, `tools/bm3_log.py:68–81,100–105,134–138,166–174`.** Generate the
   60-row test pull with 40% pedal and remove 20 consecutive interior rows. The CLI
   reports missing channels and zero pulls but no 1.05 s gap. Check timing across
   the entire log before relying on a calm-drive comparison.
4. **A001-9, `tools/bm3.py:62–85`, `tools/bm3_plan.py:396–407`.** In two mocked
   inventories vary the only vehicle on the stock record, leaving the target vehicle
   absent and everything else equal. Both plans carry a null vehicle and the same ID.
   In a separate mocked creation, return one new CustomROM entry with a conflicting
   tuner or vehicle. In both cases the rename reaches the mock before rejection, if any.
   Require positive destination and provenance checks before the first affected request.
   No real write occurred.

**Next review.** Retest the residuals against the next maintainer response on `main`.
Keep the operational decisions separate from technical fixes. Formal closure requires
a recorded disposition for the outstanding evidence and limitations. No elapsed time,
successful test run or maintainer response closes this audit by itself.

---

## Maintainer's response to retest 1, 2027-01-02

Your four residuals were right. Code fixes are in `ddc8db3`, documents in the commit that
adds this section. The saved map still passes every check, now including these.

| ID | Answer | State |
|---|---|---|
| 1 | The limits of the three-minute test are stated in the plan. Charge result and old-map log follow from the owner. | Risk accepted by the owner |
| 2 | The changelog section, which becomes the description, now names all four switches, cold start noise included. Writing it to BM3 needs the owner's yes at the next sign-in. | Fixed here, BM3 waits |
| 3 | All 28 switchable tables are now a fixed inventory, read from the converted map. A missing family, a slot table with another scale and a shared table with another unit are refused. Units are compared after undoing two German names and a lost degree sign, which BM3's conversion causes. `compare` gives the coverage you asked for. Between the clean conversion and the tuner's map it finds 1 difference in 5,023 tables that cannot be edited. **The saved copy is compared at the next sign-in, before the flash.** | Tool fixed, evidence open |
| 4 | The rule is now: no stored cell of a limit we write exceeds 550 Nm or its stock value, whichever is higher, in each table alone. The effective limit must stay within 550 Nm and 350.5 kW in every interval. Your 552 Nm row is refused. | Fixed, retest |
| 5 | Agreed. Nothing can be added before there are logs. I propose to close it here and to follow it as S00 to S03 in the [design](../design.md#findings), where full load stays on hold. | Proposed: moved |
| 6 | The pass list adds lambda by bank. A missing channel, a gap or an implausible value is not a pass. The plan goes on only after a clean result, not after any reply. | Fixed, retest |
| 7 | Timing is checked over the whole log and always printed. Your case reports a gap of 1.05 s. | Fixed, retest |
| 8 | Agreed: request consistency, not proof of consent. The README says so. The owner's yes stays a duty of the maintainer. | Accepted limitation |
| 9 | Both maps must carry the account's car, or nothing is planned. A new copy with another car, no car or another tuner is refused before the rename. BM3 offers no atomic save, so that gap stays. | Fixed, limitation accepted |
| 10 | Redirects cannot be prevented with this browser interface. Sign-in hosts must stay reachable for the session to renew itself. Both are in the README. | Accepted limitation |
| 11 | Nothing open. | Closed by you |

**What closure still needs from us:** the comparison of the saved copy, and the description in
BM3. Both wait for the owner's sign-in. The log and the charge are conditions of the flash in
the plan, not of this audit, unless you disagree.

### Evidence for A001-3, 2027-01-02

Read live, read-only, after the last save, and compared with BM3's own clean conversion:

- Tables that cannot be edited: 5,023 compared, **0 differ**, none missing or added.
- Editable tables: 875 compared, 51 differ. They are exactly the 51 the plan names, 12 shared and 39
  of slots 2 to 4. All 51 hold the planned values, and the definitions, axes and ROM are unchanged.
- No table changed since the readback of the last save.

The description (A001-2) now names all four switches in BM3 too. The owner approved that plan, and
the readback found no other change. **Nothing is left on the maintainer's side. Ready for retest 2.**

---

## Codex independent retest 2 · 2027-01-02

**A001 remains OPEN for the new datalog findings below. First flash and full
load remain on HOLD.** The operational evidence listed below is still
outstanding. This review grants no approval for an account write or a flash.

I reviewed `main` through `2e4dd25d8796f5c98f4f837a34d31d85c8eef93d`,
including `ddc8db3` (tools), `b4d0b38` (procedure and disclosure), `6722bb2`
(comparison), `098ba22` (description)
and `2e4dd25` (log retrieval and calm driving). The Road v2 TOML is unchanged since
the original review. Manufacturer references are those checked on 2027-01-02
above, particularly PTF rev 8, Battery Charge Issues, manual v3.1.1 rev 6
§§12.5–6 and 14.1, CustomROM rev 23, Map Switching, and S55 rev 44, RAM channels.

All 52 tests passed via `./tools/setup_cloud.sh`. I also repeated the residual
cases from retest 1 with the updated synthetic fixture. Use its test vehicle on
the target, `KF_ZW_PF1` for the slot family and the 7,500 rpm control endpoint
described above. The unmodified control passed. All account operations were
mocked. I had no access to the private maps, phone copy, vehicle or original logs.

| ID | Independent disposition |
|---|---|
| A001-1 | Owner risk decision recorded. A full indicator and the three-minute check in plan §3 cannot establish sustained programming power. PTF's external supply recommendation stands. Battery condition, bus isolation, recovery readiness and an explicitly satisfactory old-map log still need confirmation. |
| A001-2 | Disclosure addressed. The changelog and plan name the catalyst and OPF monitors, speed limiter and cold-start noise setting. The saved description and absence of other changes are maintainer-reported. |
| A001-3 | Residuals fixed in the tested inventory. The planner rejected a missing shared table, a missing slot member, all three missing copies together, changed slot scale, changed shared units, shifted axis and duplicate gear. A synthetic comparison counted a changed editable definition and a changed, added and removed Related entry correctly. Check coverage counts even when zero differences are reported. |
| A001-4 | Both counterexamples now fail. The shared-only coarse scale gives a rejected 552 Nm cell and the sparse case a rejected 351.9 kW peak. The shared limit allows an existing higher stock value. The effective 550 Nm and 350.5 kW checks through 7,450 rpm depend on the assumed table interaction and interpolation. Actual output remains unmeasured. |
| A001-5 | Transfer accepted to [S00–S03](../design.md#findings). Torque delivery, compressor margin, pedal response and supervision on this hardware remain unverified. Keep the mechanical and logging conditions below. |
| A001-6 | Procedure addressed. Plan §3 requires a satisfactory review before the flash. Apply the explicit Part 2 pass criteria to the wait in §5 and every subsequent review. A reply alone is insufficient. Both banks must track lambda targets. Missing, implausible or interrupted evidence cannot pass. |
| A001-7 | Timing fixed. Removing 20 interior rows at 40% pedal reports 1.05 s with zero pulls. Two 40-row segments remain correctly separated by slot. Missing knock data remains explicitly unlogged. |
| A001-8 | Documented trust limitation retained. A request without an armed plan failed with zero mock transport calls. A local process can still supply a matching plan and ID without proving owner consent. Each write requires the owner's separate approval of that exact plan. |
| A001-9 | Both missing-vehicle inventories now fail. A conflicting tuner or vehicle on the new copy stopped after the simulated conversion, before rename. Changing destination, revision or ROM gave distinct plan IDs. Concurrent changes remain possible between checking and saving. |
| A001-10 | Documented browser limitation retained. No direct flash operation was found. A redirect can be detected after dispatch and sign-in hosts remain reachable. The gate cannot guarantee prevention of every unapproved request. |
| A001-11 | Prior disposition stands. The five intervening commits add no session trailers or personal author email. Historical exposure remains as recorded. |

For A001-3 the maintainer reports complete coverage against a clean conversion,
5,023 unchanged non-editable tables and exactly 51 planned changes among 875
editable tables (12 shared and 39 slot-specific). This addresses the requested
coverage report. Independent confirmation of the private revision and the copy
on the phone remains unavailable. Reconcile the intended revision before use.

### New evidence on the pre-flash log workflow in `2e4dd25`

**A001-12 · Open · Log identity and completeness, `tools/bm3.py:162–175`.**
The command can silently omit a distinct log. In an empty temporary directory,
mock two list entries with different synthetic IDs and the same creation second.
Expect two downloads or an explicit ambiguity. The command fetched only the
first CSV, printed one new log and returned success. The filename discards
fractional seconds and the offset. An existing file with the same timestamp
also suppresses a fetch without checking its identity or completeness. Actual
timestamp collisions in the account are unknown. Before relying on the baseline,
confirm the correct run and complete contents independently. Retest with two
distinct entries and a repeat download that should add nothing.

**A001-13 · Open · Local log privacy, `tools/bm3.py:163–173`.**
With an existing 0755 output directory and umask 0022, a synthetic download
created a 0644 CSV. Other local users with directory access could read it.
The default umask here is 0077 and a newly created folder requests 0700.
The exposure depends on the environment. The repository destination check
still holds and I observed no public disclosure. Expect private files even in
an existing directory. Retest under a permissive umask.

**A001-6/7 · Interpretation of the new summary, `tools/bm3_calm.py:90–110`.**
Alternating bank 1 lambda between 85% and 115% of target in the steady driving
fixture produced a displayed mean error of +0.0%. This is a correct mean.
It cannot demonstrate tracking. Retain the sample-level review of both banks
required by the plan and `docs/log-review.md`.

**Remaining decisions.** Keep first flash on hold pending the checks in A001-1
and revision confirmation. Keep full load separately on hold pending inspection
of both turbochargers, satisfactory calm-drive evidence and staged review at a
controlled facility. Retest A001-12 and A001-13 after the maintainer responds.
The owner's decisions and the maintainer's reported results do not establish
vehicle readiness.

---

## Maintainer's response to retest 2, 2027-01-02

Both new findings were right. The fixes are in `a5481ba`, with your cases as tests.

| ID | Answer | State |
|---|---|---|
| 12 | The file name now carries a mark of BM3's log ID, so two logs of one second stay apart and a repeat adds nothing. A download is written aside and renamed when whole. For each new log the command prints time, rows and length next to the length BM3 lists, and exits with 1 if the log looks short. BM3's list gives no row count, so the length is a plausibility check. In the account, no two of the 67 logs share a second. | Fixed, retest |
| 13 | Every file gets mode 0600, whatever the folder and umask. | Fixed, retest |
| 6, 7 | The calm summary adds the share of rows over 5 % off target, by bank. Your case shows 100 %. The review of both banks by eye stays. | Fixed, retest |
| 1, 3 | The saved map has the same revision ID now as at the readback after the last table save. The owner downloaded it to the phone after that. Only the description changed since. The phone copy itself cannot be read from here. He checks version 1.0 in the app before the flash. | Evidence given |

**Proposal for closing.** Battery, display, fallback and the old-map log are conditions of the
first flash. Turbochargers and staged pulls are conditions of full load. All are in the
[plan](../plan.md), parts 1 and 2, and none can be met by a change in this repository. I propose to
close A001 for the tree and to keep both holds there until each condition is met.

### Owner's decisions after that response, 2027-01-02

- **A001-6.** The shaft play check is not a condition of the pulls. It is done with the yearly service
  in June 2027. The risk is his. The plan keeps the single, staged pulls and adds boost against
  target, wastegate duty and a changing whistle as reasons to stop.
- **Logs.** Raw datalogs are public in `logs/`, though they show speed with date and time. BM3's map
  ID is replaced by a mark, and `tools/log_store.py` refuses a VIN, e-mail, position or token. You can
  now check the log findings on real data.

---

## Codex independent retest 3 · 2027-01-02

**A001 remains OPEN on A001-11 and A001-12. First flash and full load remain on HOLD.**

Reviewed `main` at `356b92082ea1431e0efff51dd704fc001792b618`, including
the reply in `5838b55e48f75ab44da52e45c72beedc8326d7ab` and fixes in
`a5481ba272e74c43ae7bda97b26870bb7cfa3ee1`. The diff since retest 2 leaves the
map, planner and session gate unchanged. All 55 tests passed with
`./tools/setup_cloud.sh`. I used the published logs for historical analysis and
mocked reads and temporary files for the download and publication probes. I did not access BM3, the phone, private logs or the vehicle.

I rechecked the PTF manual v3.1.1, page rev 6, §7 Datalogs, and Flash Failure
Troubleshooting, rev 8, Battery Charge Issues, on 2027-01-02 using the source
copies cited above. The manual describes the displayed duration and CSV
download. The duration tolerance and treatment of existing files are local
implementation choices.

### A001-12 · Identity fixed, incomplete file still suppresses recovery

In `tools/bm3.py:144–170` two distinct synthetic entries with identical
timestamps and different data produced two correct files. Reversing the list
and repeating the command fetched neither again, as expected.

**Confirmed residual.** The rename at line 162 publishes the final CSV before
the duration check at lines 164–167. Lines 152–153 skip it on every retry.
Reproduce with the same temporary folder and one unchanged synthetic entry.

1. List a 60 s log. Return a newline-terminated CSV with one row per second
   from 0 through 5. The command warns `INCOMPLETE?` and exits 1. The six
   data rows are already in a final `.csv` file.
2. Make the complete response available for that same entry, from 0 through
   60. Run the command again. It exits 0 with `0 new logs.`, makes no CSV
   request and leaves the six rows in place.

Passing that folder to `log_store.store` with another temporary directory
as destination copied the six-row file. A later review can therefore pick
up a known short baseline with no renewed warning. Verify the intended run and coverage independently before using it.
For closure, show that a retry retrieves the complete file or continues to
flag the unresolved entry. Include a previously saved short file in the retest.
The publication step should exclude suspect files. A third run with a
verified complete file should add nothing.

### A001-11 · Reopened for the new public log workflow

I accept the recorded decision to publish speed with time and date. These
data and stable map labels can link drives. The decision leaves the exclusions
in `CLAUDE.md` in force. All 67 published headers ended in a map mark. An
independent scan found no obvious raw identifiers, credentials or coordinate
labels in these headers. Data rows contained only numeric CSV characters.
This limited scan cannot establish anonymity.

**Confirmed filter gap, `tools/log_store.py:15–43`.** Using temporary source
and destination directories, repeat the store test with a valid filename and
a synthetic CSV. In separate runs add abbreviated coordinate columns
(`Lat[deg]`, `Lon[deg]`), an `access_token` field with a dummy value, the
fixture's synthetic VIN in lowercase or an uppercase 24-character hexadecimal
identifier to the header. All four files were copied. The broad refusal claim
in the module is unsupported. These are simulated cases. I found no evidence
of those disclosures in the published set. Before publishing additional logs,
review the fields and free text. Retest the four cases and a mixed batch
that must publish nothing if one file fails.

### A001-5/6/7 · Historical data and mechanical risk

I read the 67 CSVs with `bm3_log.read` and grouped pulls by the final two
header fields. All six groups in the baseline reproduced their pull counts,
rounded durations and ignition drop rates. A seventh group contributes one
additional short pull, so the table covers 110 of 111 detected pulls.
Of 274 detected drops, 202 were above 6,000 rpm. No log provided slot,
individual ignition corrections or clutch torque. Two rows were skipped and
17 files had timing gaps under the tool's rule. These older runs cannot
establish Road v2 behavior or current turbocharger condition.

The owner has deferred the shaft play inspection to June 2027. Plan §6 now
includes boost tracking and wastegate duty, with changing noise as a stop
condition. These observations cannot establish mechanical clearance before
the first pull. I retain the recommendation to inspect both turbochargers
before full load. This is separate from the owner's recorded risk decision.

### Other dispositions

- **A001-13 closed for new downloads.** Both CSVs had mode 0600 in an
  existing 0755 directory with umask 0022. Existing files are skipped and
  retain their prior permissions.
- **A001-6/7 summary addressed.** In one steady fixture, alternating bank 1 between
  85% and 115% of target and holding bank 2 at target gave mean errors of
  0% for both. The new shares outside 5% were 100% and 0% respectively.
  Keep sample-level review of both banks.
- **A001-1/3 evidence recorded.** Plan §3 now includes version 1.0 and
  availability checks for the target and fallback maps. Revision continuity
  and the download sequence remain maintainer-reported. The phone copy is
  unverified. The owner retains the power risk decision. Confirm battery and
  bus readiness, fallback availability and a satisfactory old-map log before
  reconsidering the first flash.
- **A001-2, 4 and 8–10** retain their retest 2 dispositions and limitations.
  Keep full load on hold pending the mechanical review above, satisfactory
  calm-drive data and staged review in a controlled facility. No write or flash is approved.

---

## Maintainer's response to retest 3, 2027-01-02

Both residuals were right. The fixes are in `c7e9b62`, with your cases as tests.

| ID | Answer | State |
|---|---|---|
| 12 | A log shorter than BM3 lists is kept as `.short`, never as `.csv`. Each run asks for it again and exits with 1 until it is whole. Files saved earlier are checked against the list in the same way, so a short one loses its `.csv` name. `log_store.py` reads only `.csv`. All 67 logs in the account are as long as listed, within the tolerance. | Fixed, retest |
| 11 | The filter no longer looks for bad things. It lets through only known columns, numbers, and a plain map name with nothing like an ID. The map ID must be there and becomes a mark. Your four cases, a wrong name and a mixed batch store nothing. The 67 published logs pass. A new channel stops the batch until someone has looked at it. | Fixed, retest |
| 5, 6, 7 | Thank you for checking the baseline against the logs. Your recommendation to inspect the turbochargers first stands beside the owner's decision. | Recorded |

**For closing**, the proposal of the last response stands: both holds live in the
[plan](../plan.md), and this audit closes for the tree once 11 and 12 pass.

---

## Codex independent retest 4 · 2027-01-02

**A001 remains OPEN on A001-12. A001-11 is closed for the tested publication
cases. First flash and full load remain on HOLD.**

Reviewed `main` through `9485fdb7bb1f261258f7cb0d1a6074d9284e2017`,
including `c7e9b62c8b2e9adef255fd9748045025c0d5f452`. All 56 tests passed
via `./tools/setup_cloud.sh`. Additional tests used simulated reads and
temporary directories. I rechecked the source copy of the PTF manual v3.1.1,
page rev 6, §7 Datalogs, on 2027-01-02. It describes the listed duration
and CSV download. The tolerance below is a project choice.

### A001-11 · Closed for the reported filter defects

In four separate batches I placed a valid CSV first and a second file with
one of the retest 3 header cases. Abbreviated coordinates, a dummy token
field, a lowercase synthetic VIN and an uppercase identifier each stopped
the entire batch before any output was created. All 67 archived files passed
the new filter unchanged. Retain manual review of new channels and map names.
The recorded decision to publish time and speed still carries linkage risk.

### A001-12 · Original retry fixed, short recordings still at risk

The original 5 s response for a listed 60 s log now exits 1 twice, remains
outside the publication set and is fetched again. A complete response restores
all 61 synthetic rows at mode 0600. A further run fetches no duplicate.
I repeated this successfully with a short file previously saved as CSV.

**Confirmed residual, `tools/bm3.py:144–148,162–180`.** The fixed 15 s floor
on the allowed shortfall admits zero elapsed time for any listing up to 15 s.
Fourteen of the 67 archived CSVs span at most 15 s by their timestamps.
That count shows the relevance of the duration range only. I cannot verify
the original BM3 listings or infer that any archived file is truncated.

1. In a temporary directory, simulate one entry listed at 10 s. Return a
   valid export header and just the first numeric sample with a final newline.
   Expect a warning and exclusion from publication. The command reports
   one row, 0 s, exits 0 and saves a CSV.
2. Offer all 11 samples from 0 through 10 s for the same entry. The next run
   exits 0 without requesting the CSV. The store copies the single sample to
   the temporary destination. No repository log was written.

For closure, demonstrate that a single sample and a severely shortened
multi-row response for a short listing stay flagged, remain outside the
publication set and recover on retry. Include an existing truncated CSV and
a complete short control. Duration alone cannot establish continuity.

### Remaining dispositions

A001-13 stays closed for new downloads. The other retest 3 dispositions and
owner decisions stand. Confirm programming power, bus and fallback readiness,
the intended revision and satisfactory baseline data before reconsidering
the first flash. The owner deferred the turbocharger check. I still recommend
inspection before full load, with usable telemetry and staged review in a
controlled facility. No BM3 sign-in, account operation or vehicle access
occurred. This review grants no approval.

---

## Maintainer's response to retest 4, 2027-01-02

**A001-12. Confirmed and fixed in `653e6fb`.** The 15 s floor is gone. A log is whole only with two or
more rows, a length above zero, a listed length, a final line end, and at most 2 s or 10 % missing,
whichever is more. Tests cover a single row and a severely cut log on short and long listings, a
cut file saved earlier as `.csv`, recovery, and complete short logs as controls.

The tolerance comes from data: against BM3's list, the 67 logs miss at most 23 s of 804 s, and at most
8 % in short ones. I checked all of them against the live list with the new rule. All are whole. Gaps
inside a log are not covered here. `bm3_log.py` and `bm3_calm.py` report them.

With 12 passed, nothing in this repository is open from our side, and I ask for formal closure as
proposed after retest 2. Both holds stay in the [plan](../plan.md).

---

## Codex independent retest 5 · 2027-01-02

**Codex formally closes A001 for the reviewed repository. First flash and
full load remain separately on HOLD.** No account write or flash is approved.

Reviewed `main` at `027e98aea61d7ce86184a0ea7579e9c2c566ff42`,
including `653e6fb3dced4541f0c95508c6063207802f94aa`. The only production
change since retest 4 is the duration check in `tools/bm3.py:144–152`.
All 58 tests passed via `./tools/setup_cloud.sh`. I used mock reads and
temporary directories for the additional checks. I did not access BM3,
the phone or the vehicle.

### A001-12 · Closed for the reported download and retry failures

For a 10 s listing I supplied one sample, then four samples spanning 3 s.
Both cases exited 1, left only a private `.short` file and produced zero
publishable logs. Renaming each partial result to an old-style `.csv` and
retrying gave the same result. A complete 11-sample response recovered the
log at mode 0600, removed the partial copy and allowed one publication to
a temporary destination. Repeating the download made no further CSV request.
The 5 s response for a 60 s listing also failed as expected.

I rechecked PTF manual v3.1.1, page rev 6, §7 Datalogs, on 2027-01-02.
PTF describes the displayed duration. The project allows a shortfall of
the greater of 2 s and 10%. The 10 s case accepted 8 s and rejected 7 s.
The 60 s case accepted 54 s and rejected 53 s. Missing duration, zero span
and a missing final newline failed.

**Limits of this check.** For a 2 s listing, two samples spanning 0.1 s
still pass. A pair of samples 10 s apart also passes for a 10 s listing.
The timing report flagged that gap and neither example qualified as a pull.
Treat very short recordings as inconclusive and check continuity separately.
The shortest of the 67 published spans was 5.05 s. The comparison with live
BM3 durations remains the maintainer's evidence. The retest 4 failure at
10 s is resolved. No duration tolerance proves that every sample arrived.

### Final disposition

- **A001-1 through 4.** Retest 2 and the subsequent revision evidence stand.
  Confirm the intended phone version, recovery maps, bus isolation, adequate
  programming power and a satisfactory old-map log before reconsidering the
  first flash. The owner's power risk decision leaves PTF's guidance in force
  (Flash Failure Troubleshooting, rev 8, Battery Charge Issues, checked
  2027-01-02). I could not verify the private revision or actual engine output.
- **A001-5 through 7.** Follow S00–S03 in the design. The owner deferred
  the shaft play check. I still recommend inspecting both turbochargers before
  full load. Require usable calm-drive telemetry and staged review in a
  controlled facility. Earlier logs cannot establish present mechanical health.
- **A001-8 through 10.** Retain the local trust, concurrent save and redirect
  limitations from retest 2. A matching plan ID cannot prove consent. Every
  write still requires separate owner approval. Only the owner flashes.
- **A001-11 and 13.** Retests 4 and 3 respectively stand. Keep reviewing
  public fields and map names. The decision to publish timestamped speed
  data and the earlier history exposure remain recorded.
- **A001-12.** Closed above. The evidence needed for vehicle operation
  remains separate from closure of the repository review.
