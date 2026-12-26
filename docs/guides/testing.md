# Testing

Tests live under `tests/` and run from the project environment with:

```bash
uv sync --locked --extra dev
uv run pytest tests/ --cov=src --cov-fail-under=90
```

The full quality gate (the same commands CI runs in `.github/workflows/ci.yml`):

```bash
uv run ruff check src/ scripts/ tests/
uv run ruff format --check src/ scripts/ tests/
uv run mypy src/ scripts/
uv run pytest tests/ --cov=src --cov-fail-under=90
uv run python scripts/vendor.py --check
uv run python scripts/z_generate_manuscript_variables.py   # token hydration + figures; CI runs it twice and diffs output
```

`pytest` enforces the `>=90%` line+branch coverage floor configured in
`pyproject.toml`. Keep tests deterministic, offline, and based on real files or
crafted temporary fixtures.
