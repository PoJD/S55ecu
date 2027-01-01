# BM3 CSV header inventory

Use Python 3.10 or later with the standard library. Run these commands from the repository root and keep the export outside Git.

```sh
python3 tools/bm3_headers.py /path/outside/repository/export.csv
python3 -m unittest discover -s tests -v
```

The tool checks the first 50 lines for a header with time in the first column and a recognized engine speed field. It accepts UTF-8 with an optional BOM and comma, semicolon or tab separators. The header must fit on one line of at most 65,536 characters. Unreadable input or an unrecognized header returns exit code 2. Processing is local. The output excludes original field names and sample values.

- `recognized_counts` counts matching columns per signal. Resolve duplicate matches before choosing a column.
- `gear` means the current gear and `slot` means the active map slot. Gear targets, gear ratios and reduction settings do not count as actual gear.
- `unrecognized_cylinders` lists cylinders without a recognized individual ignition correction header. Other naming conventions are possible. Total correction and individual ignition angles do not substitute for per-cylinder correction channels.
- `header_only` means sample quality, knock and calibration safety remain unassessed.

The parser recognizes selected English labels. The test suite uses synthetic data. See the [log review guide](../docs/log-review.md) before interpreting a recording.

## BM3 workflow

Start with the [BM3 manual](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651) v3.1.1 sections 1.1, 12.15, 12.19 and 14, the [Map Editor release](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475805) on version history, and the [source guide](../docs/sources.md). Checked 2027-01-01. These references describe user-facing features. We found no published interface in them for scripted account login or map writes.

The analyst runs the commands below. The owner can stay on the phone. Keep private inputs and reports outside the repository. No command connects to BM3, handles credentials, changes a cloud record or flashes a vehicle.

| Command | Input | Result |
|---|---|---|
| `status` | Plain text of a sign-in screen without account details | Identifies the observed English email form, check or rejection. Other states are unknown. Always stops with code 1. |
| `compare` | Two copies of Technical Details in Czech or English | Compares ROM, bootloader, software and calibration as strings. Matching IDs do not establish matching maps or DME state. |
| `plan` | Private baseline and proposed snapshot of the same revision | Reports every changed gear and scope. No approval is implied. |
| `verify` | Baseline, proposal and independent readback | Checks all supplied fields, including unchanged ones. A nonempty change requires a distinct readback revision. |

```sh
python3 tools/bm3_workflow.py status ../screen.bm3.txt
python3 tools/bm3_workflow.py compare ../first.bm3.txt ../second.bm3.txt
python3 tools/bm3_workflow.py plan ../before.bm3.json ../proposal.bm3.json
python3 tools/bm3_workflow.py verify ../before.bm3.json ../proposal.bm3.json ../readback.bm3.json
```

Exit 0 means the comparison matched or a plan was produced. Exit 1 indicates a mismatch or a stopped login review. Exit 2 indicates invalid or unreadable inputs.

### Private snapshot format

The following synthetic example uses a project-specific JSON format. It is unrelated to the opaque BM3 configuration file format. Percentages illustrate data structure only.

```json
{"map":"demo","revision":"r1","scopes":{"slot1":{"1":12},"slot3":{"1":12,"2":1}}}
```

Use a stable local map alias and a revision that can be independently verified. An alias cannot authenticate a map. Include only observed whole percentages for gears 1 through 6 under confirmed scopes (`shared` or `slot1` through `slot4`). Omit unknowns. Do not assign a reported value to any slot until its scope is known. A proposal keeps the original revision and exactly the same fields. For example, changing only the first gear in slot 3 from 12 to 15 produces one difference. Readback comparison cannot prove freshness, validate unobserved settings or establish calibration safety.

### Browser boundary

The passive Python adapter reads visible body text using a [Playwright locator](https://playwright.dev/python/docs/locators). It never navigates or submits a form. For a local test with an installed Playwright Chromium browser, run `PYTHONPATH=. python3 tests/playwright_offline.py` from the project root. This uses synthetic HTML in an offline context. The unit suite separately checks the Python interface with mocks when Playwright is installed.

Future integration needs a permitted sign-in path and evidence of the authenticated account, map identity, current revision and access rights. Keep sign-in separate from reads. Stop on a rejected challenge. Keep a proposed change separate from execution and require the owner's specific prompt for that change. Before saving, re-read the target and reject stale plans. Compare a fresh readback with the entire proposed snapshot. Follow [the project rules](../AGENTS.md) for all operations.
