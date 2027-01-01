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
