# S55ecu

Offline analysis of bootmod3 logs for a BMW M2 Competition (F87, S55, six-speed manual). The driver prefers the current third map slot, but even that slot delivers too much torque too abruptly in the midrange. The goal is finer control on country roads and a progressive pull toward the top of the rev range. Retaining the highest peak output is optional.

**Current status.** The car has a three-slot calibration. The [four-slot proposal](docs/plan.md) starts with one candidate for review. The repository contains no flashable tune. The exact DME software, editor access and available switchable tables still need verification.

## Read the evidence

- [Vehicle and dyno baseline](docs/baseline.md) distinguishes owner observations, application settings and measured peaks.
- [Analysis plan](docs/plan.md) tracks drivability, ignition, fuel, boost and display questions separately.
- [Log review](docs/log-review.md) explains what the channels can establish.
- [Independent audit](docs/audit.md) defines the evidence needed to close a finding.

## Check a CSV locally

Run from the repository root with Python 3.10 or later. No third-party packages, BM3 credentials or vehicle connection are needed.

```sh
python3 -m unittest discover -s tests -v
python3 tools/bm3_headers.py /path/outside/repository/export.csv
```

The [header inventory](tools/README.md) reports selected channel names as normalized counts. It does not evaluate samples, diagnose knock or certify a calibration.

## Contributions

Write documentation, code comments, user-facing messages and commit summaries in English. Keep original logs, images, calibration files, vehicle identifiers, private links and service records outside Git. Only publish approved summaries. Review the full diff before pushing. The ignore file cannot prevent every disclosure.
