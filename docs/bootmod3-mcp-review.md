# bootmod3-mcp review for an S55 project

**Decision · 2027-01-01.** Keep account access disconnected. Use private mobile CSV exports for log review. The reviewed server can change cloud maps and has no built-in read-only mode. There is no verified route here from the iPhone app to readable S55 tables. Leave the converted reference unflashed.

**Scope.** This is a maintainer review of [mvmcjr/bootmod3-mcp at cb79ebc3](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/README.md), separate from the [independent vehicle review](audit.md). It covers source, packaging and offline behavior. No login, live server, calibration read, cloud write, OBD connection or flash was attempted. Dependencies and service behavior were not independently certified.

## What access would it need?

The [entry point](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L22-L47) requires two web session credentials. The [startup code](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L814-L837) checks the account and opens a local stdio transport. The project does not supply a hosted iOS integration, a scoped read grant or a way to import a phone configuration export. A list of map names would establish visibility only. The [table reader](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L129-L157) rejects an unavailable or locked response. Access to the converted copy says nothing about permission to inspect a tuner map.

The [upstream introduction](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/README.md#L1-L12) identifies N20 as the tested engine. The reviewed logic accepts generic tables. We found no S55 fixture proving slot selection, shared-table semantics, scaling or coverage. Matching map metadata in the [baseline](baseline.md) cannot answer those questions.

### All 15 tool registrations

| Operation | Tools | Effect |
|---|---|---|
| Map listing and inspection | `list_maps`, `get_map_tree`, `search_tables`, `find_table_by_id`, `get_table`, `compare_maps` | Read account or cached data. A table fetch may persist a full map tree. |
| Map changes | [`save_tables`](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L363-L451), [`rename_map`](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L453-L475) | Write to existing cloud records. No ECU flash tool is registered. |
| Log retrieval | `list_datalogs`, `get_datalog_summary`, `get_datalog_stats`, `get_datalog_series` | Read account data. Opening a log may persist raw CSV. |
| Local annotations | `add_datalog_highlight`, `list_datalog_highlights`, `delete_datalog_highlight` | Local files only. Reading a corrupt store can cause a recovery rename. |

**Data handling.** [Map listings](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L240-L264) return VIN and identifiers. [Debug output](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L94-L126) can include credential prefixes and request bodies. Errors can include server responses. [Local storage](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L71-L92) keeps readable JSON and [CSV](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L180-L235). A map read prefers memory, then disk, keyed by map ID. An external revision under that ID can leave the comparison stale. The log summary and statistics offer a refresh option. The map comparison has no equivalent.

## Can the tool answer our questions?

| Question | Finding and practical consequence |
|---|---|
| How does slot 3 differ from slot 1? | [The tool](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L512-L582) requires two distinct map IDs. It has no slot selector. A path filter runs after matching. A single three-slot tune needs a separate inventory of shared and slot-specific tables. |
| Are matching tables equivalent? | [Matching](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/compare.ts#L211-L295) skips ambiguous keys, but a unique external ID can pair entries in different folders with different units. Require verified slot, units, axes and scaling for each comparison. |
| Can an unchanged result hide a change? | Yes. [Alignment](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/compare.ts#L475-L504) samples B at A's breakpoints. A feature found only between those points can disappear. [Counts](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/compare.ts#L615-L648) collapse equal sampled values into “unchanged.” Compare original axes first, review both directions and flag any fallback to index comparison. |
| Is the result exhaustive? | By default, [output](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L532-L625) limits changed tables and cells to 50 each and omits unmatched lists. Retain unmatched, incomparable and truncated counts in every review. |
| Can a brief log event disappear? | [Series data](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L728-L756) defaults to a 500-point limit using a fixed stride. For 1,001 samples, an isolated pulse at zero-based index 1 is skipped. [Statistics](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/index.ts#L676-L725) scan the parsed rows. Detect events on the complete validated log before plotting. |
| Are arbitrary phone exports safe to interpret? | [Parsing](https://github.com/mvmcjr/bootmod3-mcp/blob/cb79ebc39ea7183f21de68fca6af2ab155fa77d0/src/datalog.ts#L22-L68) assumes comma separation and a first-line header. The first data row fixes the width. Quoting, metadata, short rows and duplicate columns need explicit checks. A knock flag alone cannot establish combustion safety. |

## Conditions for revisiting the decision

1. Obtain vendor-supported authorization limited to reading the requested records or use an authorized, private table export with units, axis definitions and slot paths. Do not send session credentials through chat or Git.
2. Keep any future integration independent of write tools. Require an explicit allowlist of read operations, sanitized output, private storage, revision checks and a stop on denied access. HTTP method alone cannot classify operations because table retrieval also uses POST.
3. Validate against a known S55 reference with one documented difference and an unchanged control. Confirm shared versus slot-specific tables independently. Retain all original samples for the [log review](log-review.md). This review does not approve any calibration.

## Offline verification

Node 24.24.0 ran **94 passing tests, 0 failures** from the three upstream pure-module suites. Four cache-dependent suites were skipped because no upstream private fixtures were present. In a temporary directory, only the three modules and their test files were staged. Local test import extensions changed from `.js` to `.ts` for direct execution. No packages were installed. The server entry point was excluded. The tests below add independent synthetic checks for the reviewed revision.

<details>
<summary>Reproduce the additional checks using only synthetic data</summary>

Save this block as `review.mjs` alongside a directory named `src` containing the pinned `compare.ts` and `datalog.ts`. On Linux with Node 24, run `env -i PATH="$PATH" node --permission --allow-fs-read="$PWD" review.mjs` from that isolated directory.

```js
import assert from "node:assert/strict";
import { compareMaps } from "./src/compare.ts";
import { parseDatalogCsv, resolveColumn } from "./src/datalog.ts";

function fixture(slot, axis, values, units = "unit") {
  const def = { extId: "T", id: "T", name: "Example", units,
    hasXAxis: true, hasYAxis: false, rows: "1", columns: String(axis.length) };
  return {
    mapId: "example-" + slot, engineType: "SYNTHETIC",
    nodes: [{ name: "Slot " + slot, tables: [def] }],
    tableData: { T: { def, rows: [{ values }], hAxis: { values: axis }, vAxis: { values: [0] } } }
  };
}
const a = fixture(1, [0, 2], [0, 0]);
const b = fixture(3, [0, 2], [0, 1]);
const pair = compareMaps(a, b).changed[0];
assert.equal(pair.path, "Slot 1");
assert.equal(pair.pathB, "Slot 3");
assert.equal(pair.tier, "extId");
assert.equal(compareMaps(a, fixture(3, [0, 2], [0, 0], "other")).counts.unchanged, 1);
const c = fixture(3, [0, 1, 2], [0, 1, 0]);
assert.equal(compareMaps(a, c).counts.unchanged, 1);
assert.equal(compareMaps(c, a).counts.changed, 1);
const csv = raw => parseDatalogCsv("demo", raw);
const duplicate = csv("Time,RPM,RPM\n0,1000,2000");
assert.equal(resolveColumn(duplicate, "RPM"), 1);
assert.equal(csv("Time,RPM,Flag\n0,1000\n1,2000,1").columns.length, 2);
assert.equal(csv("Time;RPM\n0;1000").columns.length, 1);
assert.equal(csv('Time,"A,B",RPM\n0,1,1000').columns.includes("RPM"), false);
assert.equal(csv("Time,RPM\n0,12abc").rows[0][1], 12);
console.log("Synthetic checks passed");
```

These assertions describe observed behavior. A change to a safer comparison or parser may invalidate them. Passing them does not establish S55 compatibility.

</details>
