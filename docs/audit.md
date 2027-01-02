# Independent audit

Codex audits, Claude maintains, the owner decides. Write each review to
`docs/audit/A001-topic.md` and up. The maintainer answers at the end of the same file.

| Audit | Topic | State |
|---|---|---|
| [A001](audit/A001-topic.md) | Road v2 before the first flash | **Closed 2027-01-02.** First flash and full load stay on hold until the conditions in the [plan](plan.md) are met |
| [A002](audit/A002-topic.md) | Other cars, the planner and Quick Start | Retest 1 left findings 1 and 2. Answered 2027-01-02, waits for retest 2. Nothing is shared before it closes |

## Where a mistake would cost most

1. **The gate**, `tools/bm3_session.py`. Can any request reach BM3 that is neither a listed
   read nor the one armed write? Can anything lead to a flash, export, transfer or delete?
2. **The planner**, `tools/bm3_plan.py`. Can a value above 550 Nm or 350 kW, a wrong slot, a
   tuner's map or an axis change get into a plan? Does verification catch every difference?
3. **Road v2** and its reasoning in the [design](design.md). Is a torque limit the right control?
   Is a stock base sound with this hardware? Is raising only
   the shared 6MT limit enough? Does the shared Sport pedal agree with torque monitoring?
4. **Privacy.** Anything in the tree or history that identifies the owner, the car or the
   account, or reproduces a tuner's work?

Maps and correspondence are private. Logs are in `logs/`. Treat the [baseline](baseline.md) figures as the
maintainer's readings. The owner can show an original if a finding depends on it.

The write requests are modelled on the web app's code and a synthetic server in
`tests/fake_bm3.py`. They created and filled Road v2 on the real account on 2027-01-02.

Others may use the tools for their own cars since 2027-01-02. So there is a fifth point:

5. **Other cars.** Can a wrong car, gearbox or ROM pass, or a candidate be written without
   `--unproven`? Does anything go off that a config does not name? Do [own car](own-car.md) and
   [another car](another-car.md) lead a stranger into something unsafe? Can `tools/quickstart.py` write
   anything without the accepted disclaimer and a typed plan ID?

## Method

Record the commit. Run `./tools/setup_cloud.sh`. Check technical claims in the
[sources](sources.md). A passing test shows what the code does with synthetic data only.

| Field | Content |
|---|---|
| ID, commit, file | A001-1, SHA, line |
| Claim | One testable statement |
| Evidence | Steps, expected and actual result |
| Impact | Which decision changes |
| Verdict | Confirmed, contradicted or not enough evidence |
| Resolution | The maintainer's answer, fixing commit and retest |
