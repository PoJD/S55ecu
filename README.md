# S55ecu

Offline analysis of bootmod3 logs for a BMW M2 Competition (F87, S55, six-speed manual). The driver prefers the current third map slot, but even that slot delivers too much torque too abruptly in the midrange. The goal is finer control on country roads and a progressive pull toward the top of the rev range. Retaining the highest peak output is optional.

**Current status.** The car has a three-slot calibration. The [four-slot proposal](docs/plan.md) starts with one candidate for review. The repository contains no flashable tune. The exact DME software, editor access and available switchable tables still need verification.

## Read the evidence

Start with the [manufacturer sources and BMW bulletin checks](docs/sources.md). Follow the [project rules](AGENTS.md) for all technical work.

- [Vehicle and dyno baseline](docs/baseline.md) distinguishes owner observations, application settings and measured peaks.
- [Analysis plan](docs/plan.md) tracks drivability, ignition, fuel, boost and display questions separately.
- [Log review](docs/log-review.md) explains what the channels can establish.
- [bootmod3-mcp review](docs/bootmod3-mcp-review.md) covers account access, slot comparisons and log sampling.
- [Independent audit](docs/audit.md) defines the evidence needed to close a finding.

## Scripted BM3 workflow

Use the [offline review commands](tools/README.md#bm3-workflow) for sign-in status, technical details, proposed gear reductions and readback comparisons. Live login, account reads and cloud writes remain unimplemented. Flashing belongs exclusively to the owner.

## Work from a phone

The driver only needs the BM3 app and a way to send a file privately to the analyst. The analyst runs the tools in a separate workspace. No laptop at the car, BM3 credentials or remote access to the vehicle are needed for this review.

1. **Start with the configuration.** In BM3, open the existing three-slot map, then the configuration summary, then **Export configuration**. Save the original in Files and attach it privately. Leave the map unchanged. If export is unavailable or unreadable, send cropped views of General and Slot 3 with account and vehicle identifiers hidden.
2. **Check the scope.** The analyst records which settings the export actually contains, separating shared settings from per-slot overrides. Check pedal sensitivity and gear reductions, including third gear. Mark missing values unknown. A settings export cannot establish the shape of the torque curve, ignition tables or knock protection.
3. **Choose an existing recording.** In Datalogs, use **Download CSV** if available. Prefer a recording after the intake change with a known active slot. Include the drive mode, gear and approximate time of any jerk if known. A useful note might read “slot 3, Sport, second gear, slight jerk near 00:18 after lifting.” Record unknowns explicitly. No new full-load run is needed.
4. **Review privately.** Check channel coverage and timing before interpreting samples. Compare the reported event with a similar smooth interval. Keep the low-load jerk, midrange torque rise and display discrepancy as separate findings. Return a short report stating what the data shows, what is missing and which question to resolve next.

The phone app in this case exposes configuration controls and declines to open the full editor. If a change requires calibration tables, prepare a revision brief for a qualified BM3 tuner. Request one separate Road candidate first, retaining the existing map. Ask which tables are shared across slots and which changes can be verified in logs. Keep the original tune and all raw data private.

See the [BM3 manual](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651), sections 7, 9.1, 12.15–12.16 and 12.19, and the [review plan](docs/plan.md).

## Set up the cloud workspace (analyst)

On Linux with Python 3.12 and `venv`, run `./tools/setup_cloud.sh` from the repository root. It creates or reuses `.venv`, installs the pinned Python packages and matching Playwright Chromium, checks numerical integration and plot rendering, then runs the unit suite and offline browser test. Use `.venv/bin/python` for subsequent commands.

Downloads need network access. On a supported Debian or Ubuntu host missing browser libraries, use `./tools/setup_cloud.sh --with-deps` with permission to install system packages. See [Playwright's browser installation guide](https://playwright.dev/python/docs/browsers#install-system-dependencies). A restricted shell may also block Chromium process startup. Run the test in an approved environment that permits browser processes.

To repeat just the browser check, run `PYTHONPATH=. .venv/bin/python tests/playwright_offline.py`. It uses synthetic HTML without contacting BM3. Re-run setup in a new workspace if the virtual environment or browser cache is missing.

## Check a CSV locally (analyst)

Run from the repository root with Python 3.10 or later. No third-party packages, BM3 credentials or vehicle connection are needed.

```sh
python3 -m unittest discover -s tests -v
python3 tools/bm3_headers.py /path/outside/repository/export.csv
```

The [header inventory](tools/README.md) reports selected channel names as normalized counts. It does not evaluate samples, diagnose knock or certify a calibration.

## Contributions

Write documentation, code comments, user-facing messages and commit summaries in English. Keep original logs, images, calibration files, vehicle identifiers, private links and service records outside Git. Only publish approved summaries. Review the full diff before pushing. The ignore file cannot prevent every disclosure.
