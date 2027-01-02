# Codex audit follow-up

Apply the [root instructions](../../AGENTS.md) and [audit procedure](../audit.md)
in every chat that handles an S55ecu audit. Claude maintains the project.
These instructions govern Codex as independent auditor.

## When the owner requests or resumes an audit

1. Fetch current `main` and check for outstanding responses immediately. Recover
   the last independent review, reviewed commit and open findings from the reports
   and Git history. A maintainer's reply or a stale index cannot close an audit.
2. Automatically set up one hourly condition watch for this repository's audits
   in **the chat where the owner made this request**, including a fresh chat after
   an earlier session ended. Use `thread_mode=existing_chat`,
   `timing_mode=condition_watch` and `RRULE:FREQ=HOURLY`. Never start a new chat.
3. Inspect existing watches first. Reuse a matching watch only if it belongs to
   the requesting chat. Otherwise create it here and pause any superseded S55ecu
   audit watch. Verify the destination, schedule and single active watch. If an
   operation or verification is unavailable, tell the owner in Czech exactly what
   remains unconfirmed and continue the independent review.
4. Include the following monitoring and stop rules in the watch prompt. Keep
   chat and automation identifiers out of Git.

## On each check

- Read current `main`. For each open audit, compare the latest independently
  reviewed commit with subsequent changes, including fixes outside this folder.
  Ignore Codex's own reports. Scheduled runs must never create another watch or
  start an audit. With no open audit, check only for a newly opened one.
- On a relevant reply or change, verify the diff and retest independently using
  the manufacturer sources and safe offline tests. Do not sign in to BM3,
  change the account, edit the calibration, approve a write or flash.
- Append evidence, reviewed SHA, disposition by ID and remaining conditions to
  the English report. Recheck upstream before pushing only that report to
  `main`. Verify the push. Report meaningful changes or new blockers in Czech
  in this chat with a link and next step. Otherwise stay silent and skip commits.
- Stop following each audit when Codex explicitly records its formal closure
  after accounting for every finding. Keep owner decisions, technical evidence
  and outstanding operational conditions separate.

## When the owner ends the session

On an actual end-of-session message from the owner, immediately pause this
chat's S55ecu audit watch, verify it is disabled and confirm in Czech before
archiving. Do this even with open findings. Leave their status intact for the
next requested audit. A question, example or discussion of this rule is not an
end-of-session message. Do not rely on an archive event.
