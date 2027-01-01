# Independent review

As of 2027-01-01, the first external audit is pending. Codex maintains the repository and prepares fixes. Claude is the intended independent reviewer. No data is sent to a reviewer automatically.

## Reproduce the result

1. Check the [manufacturer sources](sources.md) for each technical claim. Verify the section, revision, date checked and applicability to this car or software.
2. Record the exact commit with `git rev-parse HEAD`. Pick one question from the [analysis plan](plan.md).
3. List the evidence actually available. Identify any private originals the reviewer could not inspect.
4. Recalculate claims from available inputs and run `python3 -m unittest discover -s tests -v`. State the evidence and limitations for each conclusion. Synthetic tests establish software behavior only.
5. Give each finding a precise location, impact and reproduction procedure. Repeat the check on the fix commit. Keep unverifiable claims open.

## Initial checks

- Does the [baseline](baseline.md) reflect the owner's correction of D1 and D2? Is the current slot 3 still recorded as unmeasured?
- Does the plan preserve the goal of a smoother midrange than the preferred current slot 3?
- Are gear reductions distinct from measured torque and from slot-specific settings?
- Can the tests run without private files or network access?
- Are header recognition, sample quality and diagnostic conclusions assessed separately?
- Does the parser distinguish total correction, per-cylinder corrections and ordinary ignition angles?
- Is the public diff free of original data, private links and identifiers?

## Finding template

| Field | Content |
|---|---|
| ID and scope | A001, topic, reviewed SHA, file and section |
| Claim | One testable statement |
| Evidence | Source, reproduction steps, expected and actual results |
| Impact | What conclusion or decision would change |
| Verdict | Confirmed / contradicted / insufficient evidence |
| Resolution | Maintainer response, fix SHA if applicable and retest result |
