# Verification — compliance-bond-casino_royale_2006

Run these checks from a clean checkout:

```bash
uv sync --locked --extra dev
uv run ruff check src/ scripts/ tests/
uv run ruff format --check src/ scripts/ tests/
uv run mypy src/ scripts/
uv run pytest tests/ --cov=src --cov-fail-under=90
uv run python scripts/vendor.py --check
uv run python scripts/z_generate_manuscript_variables.py
```

| Surface | Verified by |
| --- | --- |
| Tests | `uv run pytest tests/ --cov=src --cov-fail-under=90` (>=90% line+branch floor) |
| Lint and format | `uv run ruff check src/ scripts/ tests/`, `uv run ruff format --check src/ scripts/ tests/` |
| Types | `uv run mypy src/ scripts/` |
| Vendored dependency | `uv run python scripts/vendor.py --check` |
| Manuscript sources | `python .github/scripts/check_manuscript.py` (manuscript-validation workflow) |
| Manuscript tokens and determinism | `uv run python scripts/z_generate_manuscript_variables.py` twice; CI compares the output digests |
| Versioning | version `2026.12.29` is consistent across metadata files |

## Expected results

All commands exit 0 and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.
