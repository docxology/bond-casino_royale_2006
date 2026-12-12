# docs/manuscript/ — LE CHIFFRE manuscript

**{{MISSION_TITLE}}** — special-agent mission software for *Casino Royale*
(2006), codename **LE CHIFFRE**.

Quick navigation: [`config.yaml`](config.yaml) (identity) · [`SYNTAX.md`](SYNTAX.md)
(token/figure syntax) · [`AGENTS.md`](AGENTS.md) (editing rules)

## Sections

Numbered `[0-9]*.md` sections compose the manuscript, in this order:

| File | Section |
| --- | --- |
| `00_abstract.md` | Abstract |
| `01_introduction.md` | Introduction |
| `02_methodology.md` | Methodology |
| `03_results.md` | Results |
| `04_conclusion.md` | Conclusion |
| `05_experimental_setup.md` | Experimental setup |
| `06_reproducibility.md` | Reproducibility |
| `07_scope_and_related_work.md` | Scope and related work |
| `99_references.md` | References |

`output/manuscript/` is the generated, token-resolved copy of these sections —
output, not maintained source.

Every computed numeric claim is a `{{TOKEN}}` resolved at generation time from
`src/casino_royale_2006/manuscript_variables.py` and the engines in
`src/casino_royale_2006/`. See `docs/agent_instructions.md` before editing.

## Render

Prerequisites: Python 3.11+ with `uv`; Pandoc 3.x and XeLaTeX for the PDF.

```bash
uv run python scripts/z_generate_manuscript_variables.py
```

Writes `output/data/manuscript_variables.json` and the token-resolved sections
to `output/manuscript/`. Build the PDF from `output/manuscript/` with Pandoc.
