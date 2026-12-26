# Casino Royale (2006): LE CHIFFRE — Special-Agent Mission Software

For the distribution version, checkout Python selection, dependency sources,
and citation records, see [package maintenance](docs/package-maintenance.md).

PROJECT BOND film package for *Casino Royale* (2006), mission codename
**LE CHIFFRE**. Eight deterministic, infrastructure-free domain cores bound to
the frozen BOND-API `MissionProvider` protocol by one thin adapter.

## Mission model

```mermaid
flowchart TD
    accTitle: Casino Royale 2006 implemented mission analyses
    accDescr: Holdem tournament stacks, observed villain actions, chip-flow ledger and clinical vitals feed Exact hand equity, river CFR equilibrium, ICM bubble pressure and Bayesian archetype reads; Smurf and ring chip-laundering typology scoring and PageRank/HHI flow concentration; Constrained multi-surface pursuit routing and Bayesian digitalis toxicity triage. The mission adapter returns table strategy, laundering alerts, pursuit path and antidote triage with provenance, then a debrief.
    I["Holdem tournament stacks, observed villain actions, chip-flow ledger and clinical vitals"]
    G0["Exact hand equity, river CFR equilibrium, ICM bubble pressure and Bayesian archetype reads"]
    I --> G0
    G1["Smurf/ring chip-laundering typology scoring and PageRank/HHI flow concentration"]
    I --> G1
    G2["Constrained multi-surface pursuit routing and Bayesian digitalis toxicity triage"]
    I --> G2
    O["mission.py: execute returns MissionOutcome<br/>Table strategy, laundering alerts, pursuit path, antidote triage and provenance"]
    G0 --> O
    G1 --> O
    G2 --> O
    O --> F["debrief: mission summary"]
```

The branches group implemented capabilities; they do not imply a runtime order.

**Source map:** [`poker_engine.py`](src/casino_royale_2006/poker_engine.py), [`poker_cfr.py`](src/casino_royale_2006/poker_cfr.py), [`icm.py`](src/casino_royale_2006/icm.py), [`opponent_bayes.py`](src/casino_royale_2006/opponent_bayes.py); [`laundering_detect.py`](src/casino_royale_2006/laundering_detect.py), [`laundering_network.py`](src/casino_royale_2006/laundering_network.py); [`urban_routes.py`](src/casino_royale_2006/urban_routes.py), [`poison_detect.py`](src/casino_royale_2006/poison_detect.py), [`scenarios.py`](src/casino_royale_2006/scenarios.py); [`mission.py`](src/casino_royale_2006/mission.py).

## The concept mapping

The film is the spec. Four modules implement its literal set pieces; four more
implement the question each set piece raises once taken seriously.

| Module | What it computes | Film anchor |
|---|---|---|
| `poker_engine.py` | Exact 5/7-card hand evaluation, exact turn/river and Monte-Carlo equity, pot-odds break-even and EV, frequentist opponent modelling (VPIP, aggression) and starting-hand ranges — pricing a hand against an adversary's range before recommending fold/call/raise. | the high-stakes finale |
| `poker_cfr.py` | Counterfactual regret minimization on the river toy game, fully enumerated (no RNG), converging to the polar near-Nash profile: value-bet the top, bluff the bottom, call the middle. | the equilibrium behind the finale |
| `icm.py` | Tournament Independent Chip Model — exact recursion plus seeded Monte-Carlo prize equity, the all-in bubble factor, and prize-equity call decisions on the freezeout bubble. | surviving the freezeout |
| `opponent_bayes.py` | Dirichlet-multinomial posterior over tight/loose × passive/aggressive archetypes from an observed action history, evaluated in exact log space, with predictive action and expected-aggression rates. | reading Le Chiffre |
| `laundering_detect.py` | Chip-movement typology scoring: structuring (smurf bands), round-trip rings, velocity bursts, chip parking, and Brandes betweenness for collection hubs, emitting scored alerts with evidence. | the stake's funding |
| `laundering_network.py` | The structural layer over the same flows: HHI concentration, PageRank collection-account ranking, label-propagation communities, conservation imbalance — an independent detector that finds the washer at value-neutral churn. | the laundering structure |
| `urban_routes.py` | A directed, feasibility-constrained mobility graph (ground/roof/wall/rail) planned with weighted Dijkstra and cross-checked against exhaustive search. | the rooftop/street pursuit |
| `poison_detect.py` | Digitalis triage: reference-range toxicity scoring and grading, Bayesian posterior from documented likelihood ratios, spiked-sample identification, and a deterministic antidote plan. | the spiked martini |

Three supporting modules complete `src/`: `scenarios.py` owns the single
canonical scenario every consumer draws from (so a number computed once is the
number shown everywhere), `gadgets.py` is the pure catalogue of published
callables, and `manuscript_variables.py` plus `figures/plotting.py` produce the
manuscript tokens and the four figures. `mission.py` is the adapter.

## The MissionProvider surface

`src/casino_royale_2006/mission.py` implements the **frozen** BOND-API
protocol. This shape is consumed by bond-cli, the coordinator, and the
orchestrator across packages and must not be reshaped:

```python
from casino_royale_2006.mission import GADGET_REGISTRY, MissionProvider, register_gadgets

p = MissionProvider()
p.film                         # "casino_royale_2006" - equals the slug; how discovery works
brief   = p.brief()            # -> MissionBrief   (codename, objectives, assets, constraints)
report  = p.recon(request)     # -> ReconReport    (findings)
plan    = p.plan(brief)        # -> MissionPlan    (one Step per engine)
outcome = p.execute(plan)      # -> MissionOutcome (live results + deterministic Provenance)
debrief = p.debrief(outcome)   # -> Debrief        (outcome + standing lessons)
```

`execute` runs `scenarios.full_snapshot(SEED)` once and folds every engine's
real output into `MissionOutcome.results`, with `Provenance` carrying the
package version, the seed, and a SHA-256 `input_hash` over the scenario
constants — never a wall-clock reading. `register_gadgets(registry)` binds the
`gadgets.GADGETS` catalogue under the film slug; `GADGET_REGISTRY` is populated
at import so a coordinator can look gadgets up without instantiating the
provider. Read `gadgets.GADGET_NAMES` rather than hard-coding the list.

## Quick start

```bash
git clone https://github.com/docxology/bond-casino_royale_2006.git
cd bond-casino_royale_2006
uv sync --extra dev                                        # deps incl. the frozen bond-api copy (vendor/bond-api)
uv run python scripts/00_preflight.py                      # protocol conformance + slug check
uv run python scripts/run_debrief.py                       # full five-stage mission
uv run python scripts/z_generate_manuscript_variables.py   # tokens + resolved prose + figures
uv run pytest tests/ --cov=src --cov-fail-under=90 -q      # the gate
uv run ruff check src/ scripts/ && uv run ruff format --check src/ scripts/
uv run mypy src/ scripts/
```

Phase CLIs: `run_brief.py`, `run_recon.py`, `run_plan.py`, `run_execute.py`,
`run_debrief.py`. Outputs land under `output/` (git-ignored, regenerable).

Coverage and test counts are deliberately not quoted here — such figures go
stale silently. The gate is `--cov-fail-under=90` (line + branch) on `src/`;
the last measured values live in
[`docs/_generated/COUNTS.md`](docs/_generated/COUNTS.md), regenerated from a
real run.

## Layout

```
src/casino_royale_2006/   eight domain cores + scenarios + gadgets + mission adapter
                          + manuscript_variables + figures/
scripts/                  thin phase CLIs (bootstrap + forward; no business logic)
tests/                    zero-mock, deterministic test suite
docs/manuscript/               config.yaml + {{TOKEN}} prose sections + references.bib
docs/                     behavioural rulebook, architecture, protocol, testing doctrine
```

## Documentation


[Documentation index](docs/README.md).
- [`docs/agent_instructions.md`](docs/agent_instructions.md) — read first.
- [`docs/architecture.md`](docs/architecture.md) — module-by-module architecture.
- [`docs/testing_philosophy.md`](docs/testing_philosophy.md) — the no-mock doctrine.
- [`docs/protocol.md`](docs/protocol.md) — bond-api binding + the frozen surface.
- [`docs/_generated/COUNTS.md`](docs/_generated/COUNTS.md) — measured test/coverage.

> Canonical remote: <https://github.com/docxology/bond-casino_royale_2006>.
> `bond-api` is vendored at `vendor/bond-api`, its upstream commit recorded in
> `vendor/bond-api/PROVENANCE.json`, not a published index package.

## Repository compliance pointers

- License: [LICENSE](LICENSE) (MIT or as declared in the repository).
