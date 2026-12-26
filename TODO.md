# TODO — casino_royale_2006 (LE CHIFFRE)

PROJECT BOND film package for *Casino Royale* (2006): eight pure, deterministic
domain cores (poker equity/pot-odds, river CFR, ICM, Bayesian opponent
archetypes, laundering typologies, laundering network analytics, parkour
routing, digitalis triage) plus `scenarios.py`, `gadgets.py`,
`manuscript_variables.py`, `figures/plotting.py`, and the frozen BOND-API
adapter `mission.py`. **Verified state, re-measured 2026-12-24 after the
round-2 remediation (Python 3.15.2, `uv run pytest tests/
--cov=src --cov-fail-under=90`): 218 tests passed, 0 skipped, 0 failed; 97.52%
line+branch coverage on `src/`.** `ruff check`, `ruff format --check`,
`mypy src/ scripts/`, and `scripts/z_generate_manuscript_variables.py` (66
tokens, 9 sections, 4 figures) all exit 0; `git status --short` is clean.

Open work only. Completed phases live in git history and in the manuscript.

## Open work

### Correctness

**None open.** All nine findings recorded in
`../output/verify/casino_royale_2006.json` were re-checked against the tree at
this commit and each is remediated in shipped code, not merely in prose:

| Audit finding | Where it was | Evidence it is closed |
|---|---|---|
| Fabricated AA-vs-KK oracle | `docs/testing_philosophy.md` | `tests/test_poker_engine.py` `test_published_showdown_oracle` exists and runs (AA-vs-KK equity + seven published showdown matchups) |
| Archetype → range selection did not exist | `docs/manuscript/02_methodology.md`, `docs/architecture.md` | `poker_engine.py:585 range_key_for_archetype`, `:610 range_for_archetype`, `ARCHETYPE_RANGE_KEYS` at `:570`; pinned by `tests/test_poker_engine.py:437-446` |
| False "169 canonical hand classes" numeral | `docs/manuscript/02_methodology.md` | now `{{POKER_RANGE_CLASSES}}`; prose at `02_methodology.md:38-41` names 169 only as the space it is *not*; bound by `tests/test_manuscript_variables.py:171-186` |
| "never a named suspect" contradicted by `as_dict` | `docs/architecture.md` | rewritten at `docs/architecture.md:92-97` to the precise sense (only `any_flagged` is a verdict); named verdict decided in `scenarios.named_verdict` (`scenarios.py:314`) |
| Inverted pot-odds justification | `docs/manuscript/03_results.md` | `03_results.md:16-18` now reads "the probability of winning exceeds the price the pot is laying" |
| Incommensurable route costs juxtaposed | `03_results.md`, `00_abstract.md` | both now price each route under both weightings via `{{ROUTE_SAFEST_COST_UNDER_FAST}}` / `{{ROUTE_FASTEST_COST_UNDER_SAFE}}` and state non-comparability explicitly |
| Tautological `NET_FLAGGED` gate | `tests/test_manuscript_variables.py` | replaced by `test_net_flagged_token_is_a_named_verdict_not_merely_any_flagged` (`:139`), which drives a ghost-flow negative control where `any_flagged` is True and the named verdict is False |
| Figure "coverage theatre" | `tests/test_figures.py` | 10 tests now; content assertions on plotted values (`:49`, `:69`, `:97`, `:136`, `:160`) not just file size |
| `recommended_raise_margin` dead export | `poker_engine.py` | now consumed on the production path: `scenarios.py:173` passes it into `recommend_action` |

### Verification (claims not yet bound by a test that can fail)

V1, V3, and V5 were closed in the round-2 pass below; their binding tests are
recorded there. V2, V4, and D1 were closed on 2026-12-26 — see "V2 closure" and "V4/D1 closure" below. No verification item remains open.

| # | What is unbound | Where | Done looks like | Command |
|---|---|---|---|---|
### V2 closure (2026-12-26)

**V2 closed.** `uv run pytest tests/ --cov=src --cov-report=term-missing -q`
now reports **100.00%** line+branch coverage (1495 stmts / 518 branches, 0
missed) and all previously named lines have left the Missing column:

- `icm.py`: 51, 81, 123→128, 136, 210 — empty-prizes validation, prize-slice
  exhaustion, zero-stack tail in `monte_carlo_icm`, negative `pot_after_call`.
- `poker_engine.py`: 245, 285, 324, 350→346, 366, 374, 380, 393, 424 — duplicate
  cards, oversized board, one-runout clamp, undrawable pair/rank/suit/offsuit
  classes, invalid `ev_of_call` price.
- `laundering_detect.py`: 78 (`total_in` now uses `_iter_incoming`), 153
  (defensive skip of a neighbour absent from the player set), 209, 211
  (non-transfer and below-threshold return legs in `round_trips`).
- `laundering_network.py`: 162 (empty `page_rank`), 182 (zero-mass vector
  skip at `damping=1.0`), 220→233 (label propagation exhausting its iterations
  before convergence).
- `urban_routes.py`: 309 (depth cap), 316 (cycle edge skipped), 318
  (infeasible edge skipped).
- `poker_cfr.py`: 70 (`_InfoSet.average_strategy` before any accumulation).
- `manuscript_variables.py`: 303 (`_find_tokens` on an unclosed placeholder).
- `opponent_bayes.py`: 103 — verified unreachable (`exp(0) == 1.0` makes the
  normaliser `total >= 1.0`); the dead uniform fallback was removed and a long
  history test pins a normalised posterior.

### Documentation

**None open.** D1 is closed (2026-12-26): `docs/testing_philosophy.md:17`
now names the unified published showdown oracle (AA-vs-KK equity + seven
published completed-board matchups), states the equity measurement's measured
sensitivity boundary, and names the ranking/kicker oracles; see "V4/D1 closure"
below.

### Extension (genuine future work, suite-level)

These are declared integration points with sibling packages, not gaps in this
package. Each states today's state and the acceptance criterion, so the swap
can be verified rather than assumed.

| # | Work | Current state | Done looks like | Command |
|---|---|---|---|---|
| X1 | Delegate provenance persistence to `bond_utilities.mission_io.record_provenance_outcome`. **Now unblocked** — the helper exists at `../bond-utilities/src/bond_utilities/mission_io.py:153`. Note before adopting: it stamps `started_at` from `datetime.now(timezone.utc)` unless `started_at=`/`now=` are supplied, which would violate this package's zero-wall-clock determinism rule (see the "Deterministic" bullet in `AGENTS.md`) and break `tests/test_scripts_smoke.py::test_regeneration_is_byte_identical_across_a_clock_tick` if the value ever reached a persisted artifact. | `mission.py:237-242` builds a `Provenance` inline (the frozen protocol requires the object, `wall_time_s=0.0` at `:241`) and persists nothing to disk; `bond-utilities` is not a dependency (`pyproject.toml:18-22` lists only `bond-api`, `matplotlib`, `pyyaml`). | `execute` writes through the shared helper with an injected timestamp, `MissionOutcome`'s public shape and field values are unchanged, and reruns stay byte-identical — proven by `tests/test_mission.py` passing untouched. | `uv run pytest tests/test_mission.py -v` and `uv run python scripts/run_execute.py` twice, diffing the output |
| X2 | Bind the film through an entry-point registry if the suite adopts one. | No registry exists. `bond-orchestrator` binds real films by lazy slug import via `../bond-orchestrator/src/bond_orchestrator/film_providers.py` (`load_film_providers`); reference providers in `providers.py` are a separate, deliberately unrelated registry. `scripts/00_preflight.py` performs exactly the orchestrator's check. | The package is discoverable both ways during any transition, with `MissionProvider.film == "casino_royale_2006"` (`mission.py:68`) still authoritative. | `uv run python scripts/00_preflight.py` |
| X3 | Adopt `bond-utilities` ciphers/clock for mission naming and timestamp handling if a later phase needs them. | Not used. The codename is the module constant `_CODENAME` (`mission.py:46`) and provenance carries no clock (`wall_time_s=0.0`, `mission.py:241`). | The dependency appears only in `mission.py`/`scripts/`, and the eight domain cores still import with `bond-utilities` absent. | `uv run python -c "import casino_royale_2006.poker_engine, casino_royale_2006.icm"` in an env without bond-utilities |

## Known limitations (not bugs)

Accepted and deliberate. Recorded here so they are not re-litigated as defects.

- **The AA-vs-KK equity check's ±2.0-point tolerance is a judgement call, not
  a derived requirement.** It is justified by measurement — s.e. ≈ 0.46 points
  at 200 runouts × 36 suit combinations, so the tolerance is ≈4 s.e. — and the
  test is deterministic under the fixed seed, so it cannot flake. The honest
  scope: *if the sampling budget in `_assert_aa_vs_kk_equity` is ever changed,
  the tolerance must be re-derived from the new standard error.*
- **The AA-vs-KK equity measurement covers the equity pipeline; the showdown
  rules are covered by the same oracle's published matchups.** The unified
  `test_published_showdown_oracle` runs both the sampled AA-vs-KK equity check
  and seven published completed-board matchups (category order and kickers)
  through `monte_carlo_equity`. Reinjecting any of the seven evaluator defects
  turns it red 7/7 (`test_published_showdown_oracle_turns_red_under_each_ranking_defect`),
  and `test_category_ranking_matches_the_published_order` /
  `test_within_category_tiebreaks_follow_the_published_kicker_order` pin the
  rules directly on `evaluate_5`.
- **The domain cores are engineering exemplars, not licensed systems.** The
  per-module non-claims (ICM's proportional-finish assumption, the untuned
  laundering thresholds, declared-not-fitted Dirichlet priors, the un-calibrated
  network risk score, the fixed-cost route model, non-medical toxicology) are
  stated in `docs/manuscript/07_scope_and_related_work.md` and are deliberate scope,
  not backlog.
- **Only one canonical scenario exists** (`scenarios.py`, `SEED = 17`). That is
  the design: one number computed once is the number shown everywhere. V5 asks
  for a *parameterized* negative control, not a second canonical scene.
- **Published.** Canonical remote is
  <https://github.com/docxology/bond-casino_royale_2006> (`main`); `bond-api`
  is vendored at `vendor/bond-api`, not an index package.

## Verification

Every command below was run at the commit that introduced this file; the stated
outcome is what it produced.

```bash
cd bond-casino_royale_2006

uv run pytest tests/ --cov=src --cov-fail-under=90 -q
#   -> 218 passed; TOTAL 97.52% line+branch; "Required test coverage of 90% reached"

uv run ruff check src/ scripts/ tests/          # -> All checks passed!
uv run ruff format --check src/ scripts/ tests/ # -> 43 files already formatted
uv run mypy src/ scripts/                       # -> no issues found in 24 source files

uv run python scripts/00_preflight.py                    # -> protocol conformance + slug, exit 0
uv run python scripts/z_generate_manuscript_variables.py # -> 66 tokens, 9 sections, 4 figures, exit 0
#   exits 1 on an unresolved {{TOKEN}} or a malformed single-brace {TOKEN}

grep -rn "unittest.mock\|MagicMock\|@patch\|create_autospec" tests/ src/ || echo Clean
rg "template[_]code_project" . --glob '!uv.lock' --glob '!.git/**' || echo Clean

git status --short   # -> empty after commit
```

If `uv` reports `Failed to initialize cache` or `Operation not permitted`, that
is a sandbox restriction, not a package failure — re-run with the sandbox
disabled. After any change that moves the numbers, regenerate
`docs/_generated/COUNTS.md` from a real run rather than editing it.


## Round-2 (2026-08-06) - hostile-review hardening + verification closure

**Agent:** round-2 improvement pass. Baseline to final: tests 199->207 passed (0
skipped / 0 failed); line+branch coverage **97.15% -> 97.51%** on `src/`
(`--cov-fail-under=90`). `ruff check`, `ruff format --check`, `mypy src/
scripts/`, `scripts/00_preflight.py`, and
`scripts/z_generate_manuscript_variables.py` (66 tokens, 9 sections, 4 figures)
all exit 0. Working tree committed clean.

### Findings (hostile review) and fixes, with test evidence

| # | Finding | Where | Fix | Regression / negative-control test |
|---|---|---|---|---|
| R2-1 | **Offsuit starting-hand classes could be drawn as *suited* pairs.** `_cards_for_class` picked the low card independently of the high card's suit, so `AKo`/`AQo`/`AJo`/`KQo` returned a same-suit pair ~25% of the time - silently substituting AKs for AKo and tilting the sampled opponent range (and the equity it prices) toward suited hands. Measured before the fix: 189 same-suit per 800 draws per class (approximately the published 25%). | `poker_engine.py::_cards_for_class` | The offsuit branch now constrains the low card to a suit the high card does not occupy; if no such live low card exists the class is declared un-drawable (`None`), which the caller already tolerates. | `tests/test_poker_engine.py::test_offsuit_range_hands_never_share_a_suit` - 0 same-suit pairs across 60 seeds x 4 offsuit classes over the canonical dead set (previously ~25%). |
| R2-2 | **`exact_icm_equity` raised `ZeroDivisionError` on multi-busted states.** The recursion divides by `total = sum(remaining)`; when an ICM win/lose probe leaves a surviving set with zero total chips (e.g. `bubble_factor` over a field that already holds a busted 0-stack short stack), `remaining[target]/total` divides by zero. Verified: `icm.bubble_factor((10,1,0),(20,0,0),0)` raised `division by zero` before the fix. | `icm.py::exact_icm_equity._eq` | When `total == 0` (all survivors busted) the next prize is shared equally among them - no division by zero; the probe now returns the hand-derived bubble factor 10.0. | `tests/test_icm.py::test_bubble_factor_tolerates_a_field_with_a_busted_short_stack` and `test_exact_icm_shares_the_next_prize_over_a_zero_stack_mass`. |

### Verification closure (previously-open TODO items now bound by a failing-capable test)

| Item | New test binding |
|---|---|
| **V1** (round-trip never ran inside `detect`) | `tests/test_laundering_detect.py::test_detect_round_trip_contributes_a_ring_reason` drives `detect` with a ring flow and asserts the `roundtrip:1` reason plus score; `laundering_detect.py` 286-289 leave the Missing column. |
| **V2** (residual edge branches) | Tie branch: `tests/test_poker_engine.py::test_exact_equity_records_ties_on_a_paired_flop`. `inf` bubble factor: `tests/test_icm.py::test_bubble_factor_returns_inf_when_doubling_cannot_grow_equity`. |
| **V3** (cross-detector agreement) | `tests/test_scenarios.py::test_cross_detector_agreement_on_the_named_suspect` - both layers catch Le Chiffre, and *only* Le Chiffre (negative control on the name). |
| **V5** (never a `fold` on the production snapshot path) | `poker_snapshot` gained optional `pot`/`to_call` overrides (defaults = the canonical constants; this is a *parameterized* negative control, not a second canonical scene); `tests/test_scenarios.py::test_poker_snapshot_can_recommend_fold_at_an_unfavourable_price` proves the same snapshot path can refuse a hand. |

### Manuscript

- `docs/manuscript/02_methodology.md` now states the range-fidelity guarantee (an
  offsuit class is always sampled with two different suits).
- Regenerated `output/data/manuscript_variables.json` + resolved prose + the 4
  figures; byte-identical across a clock tick. The corrected range moved the
  live poker-equity token to **45.62%** - a direct, live consequence of R2-1.

### Final gate numbers (this commit)

- **207 passed, 0 skipped, 0 failed; 97.51% line+branch** on `src/`.
- `ruff check` / `ruff format --check` (38 files) / `mypy src/ scripts/` (23
  files) all clean; `00_preflight.py` exit 0.
- `z_generate_manuscript_variables.py`: 66 tokens, 9 sections, 4 figures, exit 0.

### Left for a future round

- `opponent_bayes.py:103` (uniform-posterior fallback on `total <= 0`) is
  *provably unreachable* - the maximum log-weight maps to `exp(0)=1`, so
  `total >= 1` always. Consider removing it as dead defensive code (low risk,
  low priority).
- `poker_engine.py` `None`-return branches from `_cards_for_class` (undrawable
  classes) are guarded by the caller but not individually pinned; a test showing
  `iter_opponent_hands` yields *fewer* hands (no crash) when a class is
  undrawable on a near-full board would close them.
- `urban_routes.py:309,316,318` (`brute_force_path` depth cap + infeasible-edge
  skip) remain un-pinned; a small-graph brute-force cross-check under a depth
  cap would cover them.

## Workflowz review — 2026-11-10

Bounded read-only pass over the supplied excerpts (root `AGENTS.md`/`README.md`, the phase CLIs, `gadgets.py`, `opponent_bayes.py`, `poker_cfr.py`, `.python-version`, `pyproject.toml`). No production mock/fake/stub/`NotImplementedError` substitute surfaced; the uniform-prior fallback at `opponent_bayes.py:102-104` and the zero-reach uniform strategy at `poker_cfr.py:69-70` are real mathematical guards, and the residual-branch coverage for both is already tracked as V2. Existing V1–V5/D1/X1–X3 entries are left untouched and not re-litigated here.

### Runtime and analysis-target consistency

- [ ] **R1 (P2) — Decide and document the supported interpreter floor, then align `requires-python` and the static-analysis targets with it.** Observable outcome: `pyproject.toml` states one deliberate floor and the type/lint targets no longer silently disagree with it. Exact current pins: `.python-version:1` is `3.15`; `pyproject.toml:17` declares `requires-python = ">=3.11"`; `pyproject.toml:78` sets `python_version = "3.12"` for mypy; `pyproject.toml:99` sets `target-version = "py310"` for Ruff, i.e. Ruff currently analyses against a 3.10 grammar that the package does not even claim to support, while mypy assumes 3.12. The last verified run recorded in `TODO.md:8-10` used Python 3.14.9, so nothing here proves the lower pins are broken — the defect is that the three settings encode three different answers and none is justified in-tree. Resolve by evidence, not by bumping: either (a) keep `>=3.11` as an intentional compatibility floor, move `target-version` to `py311` and `python_version` to `3.11` so both tools check the floor actually promised, and add a one-line comment at each pin naming that constraint; or (b) if 3.11/3.12 support is not a real requirement, raise `requires-python` to the tested line and set both targets to match it, recording the reason. Preferred target remains 3.15.2 for the development pin only if a dependency, fixture or reproducibility constraint does not require otherwise; `uv.lock` was not in this packet, so do not change `.python-version` until the locked interpreter is read. Dependencies/constraints: the vendored `bond-api` (`pyproject.toml:33-38`) and `vendor/` are excluded from Ruff/mypy (`pyproject.toml:77`, `:97`) and must stay byte-identical; keep the `>=3.11` choice compatible with `bond-api`'s own floor before lowering or raising anything; this is a config-only change with no reshaping of the frozen `mission.py` surface (`AGENTS.md:58-61`). Acceptance probe from repo root: `uv run ruff check src/ scripts/ && uv run mypy src/ scripts/ && uv run pytest tests/ -q` all exit 0 with the new targets, and `uv run python -c "import sys; from casino_royale_2006 import gadgets; print(sys.version_info[:2], gadgets.GADGET_NAMES)"` prints the interpreter and the 11-name catalogue unchanged, confirming the real runtime path still imports and behaves identically after the pin alignment.

## CI workflow (2026-12-26)

`.github/workflows/ci.yml` runs the documented gate on push/PR:
SHA-pinned `actions/checkout` and `astral-sh/setup-uv`, `uv sync --locked --extra dev`,
`ruff check`, `ruff format --check`, `mypy src/ scripts/`, `pytest tests/
--cov=src --cov-fail-under=90`, `scripts/vendor.py --check`, and the manuscript
token regeneration run twice with identical output digests. Repo-level GitHub
Actions is currently disabled for this repository, so the workflow is validated
locally and by review of the steps; enable Actions to have it enforced hosted.

## V4/D1 closure (2026-12-26)

**V4 closed.** `tests/test_poker_engine.py::test_published_showdown_oracle` is
now the single external published oracle: it keeps the measured AA-vs-KK
preflop equity check and adds seven published completed-board showdown matchups
(`PUBLISHED_SHOWDOWN_MATCHUPS`) run through the same `monte_carlo_equity`
showdown path — full house beats flush, quads beat a full house, a straight
beats trips, one-pair kicker, two-pair kicker, flush top card, and the wheel
straight beats a pair. The negative control
`test_published_showdown_oracle_turns_red_under_each_ranking_defect` injects
each of the seven evaluator defects (full house below flush, quads as trips,
trips above straight, one-pair kicker dropped, two-pair kicker dropped,
ascending flush tiebreak, wheel undetected) via `monkeypatch` and asserts the
published showdown oracle fails for all 7/7. The equity measurement alone had
moved <0.1 point for 6 of 7 category swaps, which is why the matchups were
added rather than relying on the equity check alone.

**D1 closed.** `docs/testing_philosophy.md:17` now names the unified oracle and
all three layers (equity, seven showdown matchups, direct ranking/kicker
tests), states the equity measurement's measured boundary, and links the
negative control. `data/claim_ledger.yaml` and `docs/_generated/COUNTS.md`
reference the new oracle name and measurements; the TODO reference to the old
`test_preflop_aa_vs_kk_matches_published_equity` name is updated.

Gate results are recorded in the PR that closed these items (see git history).
