# Changelog

All notable changes to `compliance-bond-casino_royale_2006` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Calendar Versioning](https://calver.org/).

## [Unreleased]

### Fixed

- Conserve chips on both outcomes of an ICM call against a single bettor.
- Sample partial ranges across all live classes and choose uniformly among
  legal offsuit hands. Fully blocked ranges now terminate.
- Resolve the poker and call results from manuscript variables, validate
  their declarations, and correct all four source figure links.

### Changed

- Unified the published poker oracle: `test_published_showdown_oracle` combines the sampled AA-vs-KK preflop equity check with seven published completed-board showdown matchups; a monkeypatch negative control confirms the oracle fails 7/7 under injected hand-ranking/kicker defects. Updated `docs/testing_philosophy.md` to name the unified oracle and its measured sensitivity boundary (TODO V4, D1).

### Changed

- Replaced the generic placeholder CI workflow with the documented quality gate: SHA-pinned `actions/checkout` and `astral-sh/setup-uv`, locked `uv sync`, ruff check/format, mypy, pytest with the `>=90%` coverage floor, vendored `bond-api` provenance check, and a twice-run manuscript token regeneration determinism check. Updated `docs/guides/testing.md` and `docs/verification.md` to the same commands.

## [2026.12.29] (planned)

### Changed

- Use calendar versions for development. Keep the package, mission provenance,
  citation metadata and manuscript configuration on the same version.

## [0.1.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
