# Manuscript Status

- **Project:** bond-casino_royale_2006
- **Manuscript title:** Casino Royale: LE CHIFFRE — Special-Agent Mission Software
- **Location:** `docs/manuscript/` (canonical source). `output/manuscript/` holds token-resolved copies produced by `scripts/z_generate_manuscript_variables.py`; it is generated, never edited by hand.
- **Type:** Maintained film-package manuscript (9 section files: `00_abstract.md` … `07_scope_and_related_work.md`, `99_references.md`), plus `config.yaml`, `preamble.md`, `references.bib` and the `AGENTS.md` / `SYNTAX.md` sidecars.
- **Status file purpose:** Tracks publication-readiness of the content in this directory. The numbered sections are the maintained source; every metric in them is a `{{TOKEN}}` hydrated from `config.yaml` and `src/casino_royale_2006/manuscript_variables.py`, so no result is hand-authored.
- **Current revision:** the repository `HEAD` — this status file is tracked alongside the code it describes, so it is not pinned to a stale SHA. An earlier manual pin (`e3f7dc5382993b981ceda63a31384f3cfdd96d5e`) is retained only as a historical record and no longer describes the tree.
- **Publication decision / evidence boundary:** `config.yaml` `publication:` records only a committed date stamp, the MIT license, the suite checkout label and the codename branding — no venue, repository record or DOI. Nothing beyond that is claimed here.
