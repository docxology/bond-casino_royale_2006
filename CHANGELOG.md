# Changelog

All notable changes to `compliance-bond-casino_royale_2006` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Replaced the generic placeholder CI workflow with the documented quality gate: SHA-pinned `actions/checkout` and `astral-sh/setup-uv`, locked `uv sync`, ruff check/format, mypy, pytest with the `>=90%` coverage floor, vendored `bond-api` provenance check, and a twice-run manuscript token regeneration determinism check. Updated `docs/guides/testing.md` and `docs/verification.md` to the same commands.

## [0.1.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
