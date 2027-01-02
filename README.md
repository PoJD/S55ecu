# S55ecu

Map configs and tools for one BMW M2 Competition (F87, S55, six-speed manual) tuned
with bootmod3 (BM3). The goal is finer control on country roads: a milder midrange and
a pull that keeps building toward the top. Peak power is optional.

A map is a short [TOML file](maps/road-v2.toml). The tools read the owner's BM3
account, show exactly what the file would change, make the change after the owner
approves that plan, and read the whole map back. **They cannot flash a car.** The owner
does that in the BM3 app.

**Status, 2027-01-02.** [Road v2](docs/design.md) is complete in the owner's account and read
back. **It is not flashed yet, so nobody has driven it.**

[![Torque of the four maps against stock](docs/images/torque.svg)](docs/maps-vs-stock.md)

**Want to try it?** All of it is a private experiment at your own risk. We guarantee nothing.

- The same car, a manual M2 Competition, and our maps as they are: [Quick start](docs/quick-start.md).
- With your own values, or by hand: [Your own car](docs/own-car.md).
- A DCT or another S55: [Another car](docs/another-car.md), which also says what we need to add yours.

| Read | For |
|---|---|
| [Workflow](docs/workflow.md) | Signing in from a phone, approvals, flashing |
| [Changelog](CHANGELOG.md) | Map versions, flashes and account changes |
| [Plan](docs/plan.md) | What to do next, step by step, then why and how it is read |
| [Design](docs/design.md) | What Road v2 does, why, and the open questions |
| [Baseline](docs/baseline.md) | The car, the current tune and what the logs show |
| [Sources](docs/sources.md) | What PTF and BMW document, and where BM3 differs |
| [Tools](tools/README.md) | How the code works and what it refuses |
| [Audit](docs/audit.md) | Independent review |
| [Maps against stock](docs/maps-vs-stock.md) | What each map changes, in pictures |
| [Quick start](docs/quick-start.md) | The same car, our values, the shortest way |
| [Your own car](docs/own-car.md) | The same car, your values, every step explained |
| [Another car](docs/another-car.md) | DCT and the rest: check it yourself, then a pull request |

Claude maintains the project under [CLAUDE.md](CLAUDE.md). Codex audits it under
[AGENTS.md](AGENTS.md). Values here suit one car with its own hardware. They are not a
tune for any other.

[MIT licence](LICENSE). Not connected with BMW or with PTF, the maker of bootmod3.
