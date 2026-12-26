# COUNTS — LE CHIFFRE (live, regenerated — do not hand-edit)

Generated from an actual gate run; update after any edit by running:

```bash
uv run pytest tests/ --cov=src --cov-fail-under=90 -q 2>&1 | tail -20
```

## Test suite

- **238 tests passed**, 0 skipped, 0 failed (2026-12-26, Python 3.15.2).
- Zero mocks: no `unittest.mock` / `MagicMock` / `@patch` / `create_autospec`
  in `tests/` or `src/`.
- Deterministic: fixed seeds, seeded RNG, fully enumerated CFR / ICM / Bayesian
  engines, and no wall-clock anywhere on the persisted-artifact path — the
  manuscript's publication stamp is the committed `publication.date` in
  `docs/manuscript/config.yaml`, not `datetime.now()`.

## Coverage on `src/`

- **100.00%** line + branch (gate: `--cov-fail-under=90`), `branch = true`
  (1495 statements / 518 branches, 0 missed).
- At 100%: every module under `src/casino_royale_2006/`.
- Residual branches: none. The V2 misses were closed with real inputs in the
  2026-12-26 pass; the one provably unreachable branch
  (`opponent_bayes.py` uniform fallback) was removed.

## Static gates

- `uv run ruff check src/ scripts/ tests/` — all checks passed.
- `uv run ruff format --check src/ scripts/ tests/` — 43 files already formatted.
- `uv run mypy src/ scripts/` — no issues found in 24 source files.
- `uv run python scripts/vendor.py --check` — exit 0; `vendor/bond-api: ok`,
  0 findings.
- `uv run python scripts/z_generate_manuscript_variables.py` — exit 0; 66
  tokens, 9 sections, 4 figures.

## Falsifiability probes (run 2026-08-05, reverted after each)

Every gate repaired in the verifier-remediation pass was proven capable of
failing by breaking the thing it guards:

- Published showdown oracle (`test_published_showdown_oracle`): red 7/7 under
  injected evaluator defects (full house below flush, quads as trips, trips
  above straight, one-pair kicker dropped, two-pair kicker dropped, ascending
  flush tiebreak, wheel straight undetected) through its seven published
  completed-board matchups, pinned by the negative control
  `test_published_showdown_oracle_turns_red_under_each_ranking_defect`. It is
  also red under `best_hand` selecting the worst subset (measured 72.6% vs
  published 81.94%) through its AA-vs-KK equity part. The equity measurement
  alone moved <0.1 point for 6 of 7 category swaps; the showdown matchups make
  the single oracle catch all seven.
- Published hand-ranking and kicker unit oracles
  (`test_category_ranking_matches_the_published_order`,
  `test_within_category_tiebreaks_follow_the_published_kicker_order`): red
  under the same injected evaluator defects.
- `NET_FLAGGED` named verdict: red when `scenarios.named_verdict` is degraded
  to `bool(flagged)`.
- Derived opponent range: red when `poker_snapshot` hard-codes the tight range
  again, and when the archetype's `raise_margin` is dropped.
- `path_cost`: red when it ignores its `weights` argument.
- Regeneration determinism (added 2026-08-05, after the wall-clock breach):
  `test_regeneration_is_byte_identical_across_a_clock_tick` and
  `test_generate_variables_is_a_pure_function_of_committed_inputs` both go red
  when `MANUSCRIPT_DATE` is temporarily restored to
  `datetime.now(timezone.utc)` — the artifact hash moved between the two runs,
  exactly as it had been doing in production while the old injected-`now` test
  stayed green.
- Figures: red when the poker chart plots break-even twice, the digitalis sweep
  uses a different panel, the ICM chart plots stacks instead of bubble factors,
  or the CFR chart plots a constant instead of the regret trace.
