# S55ecu

Map configs and tools for one BMW M2 Competition (F87, S55, six-speed manual) tuned
with bootmod3 (BM3). The goal is finer control on country roads: a milder midrange and
a pull that keeps building toward the top. Peak power is optional.

A map is a short [TOML file](maps/road-v2.toml). The tools read the owner's BM3
account, show exactly what the file would change, make the change after the owner
approves that plan, and read the whole map back. **They cannot flash a car.** The owner
does that in the BM3 app.

**Status, 2027-01-02.** [Road v2](docs/design.md) is complete in the owner's account and read
back. It is not flashed yet.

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

Claude maintains the project under [CLAUDE.md](CLAUDE.md). Codex audits it under
[AGENTS.md](AGENTS.md). Values here suit one car with its own hardware. They are not a
tune for any other.
