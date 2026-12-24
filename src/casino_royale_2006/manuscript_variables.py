"""Manuscript ``{{TOKEN}}`` hydration for the LE CHIFFRE mission manuscript.

Token values come from ``docs/manuscript/config.yaml`` (identity) plus **live
engine computations** via :mod:`scenarios` - never hand-authored numbers in
prose. The module is pure (stdlib + pyyaml) and deliberately does **not** import
bond-api, so manuscript generation works even if the path dependency is absent.

The produced mapping is written to ``output/data/manuscript_variables.json``
by ``scripts/z_generate_manuscript_variables.py``; the live cross-reference
test over ``docs/manuscript/[0-9]*.md`` guarantees every ``{{TOKEN}}`` referenced
in a prose section exists in this mapping.

**No wall clock.** Every value here is a function of committed inputs only:
``docs/manuscript/config.yaml``, the package version, and seeded engine output.
The manuscript's publication stamp is the committed ``publication.date`` field,
never ``datetime.now()`` - reading the clock here would put a fresh value into
``output/data/manuscript_variables.json`` on every run and break the package's
byte-identical-regeneration claim (see ``docs/manuscript/06_reproducibility.md``).
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Any

import yaml

from casino_royale_2006 import __version__, scenarios
from casino_royale_2006.gadgets import GADGET_NAMES

#: The pure domain concept modules (source of the printed concept tokens).
CONCEPT_MODULES: tuple[str, ...] = (
    "poker_engine",
    "poker_cfr",
    "icm",
    "opponent_bayes",
    "laundering_detect",
    "laundering_network",
    "urban_routes",
    "poison_detect",
)


def project_root() -> Path:
    """Absolute path to this package's repository root (three levels up)."""
    return Path(__file__).resolve().parent.parent.parent


def load_mission_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Load ``docs/manuscript/config.yaml`` (defaults to this project's config)."""
    path = Path(config_path) if config_path else project_root() / "docs/manuscript/config.yaml"
    if not path.is_file():
        raise FileNotFoundError(f"mission config not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle)
    if not isinstance(loaded, dict):
        raise ValueError(f"mission config must be a mapping: {path}")
    return loaded


#: An ISO calendar date, ``YYYY-MM-DD`` - the shape ``publication.date`` must take.
_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def manuscript_date(config: dict[str, Any]) -> str:
    """Return the committed publication date from a loaded mission config.

    This is the deterministic replacement for a wall-clock generation stamp:
    the value lives in ``docs/manuscript/config.yaml`` under ``publication.date``,
    so it changes only when a human edits and commits it, and two regenerations
    of the manuscript produce byte-identical artifacts.

    Raises:
        ValueError: if ``publication.date`` is missing or is not ``YYYY-MM-DD``.
            Failing loudly is deliberate - a silent empty default would put an
            empty stamp into the published manuscript.
    """
    publication = config.get("publication")
    raw = publication.get("date") if isinstance(publication, dict) else None
    value = str(raw) if raw is not None else ""
    if not _ISO_DATE.match(value):
        raise ValueError(
            "mission config must set publication.date to an ISO YYYY-MM-DD "
            f"calendar date (got {value!r}); it is the manuscript's committed, "
            "wall-clock-free publication stamp"
        )
    return value


#: Above this magnitude an integral float is printed with thousands separators
#: rather than ``%g``, which would render a pot of 5000000.0 as "5e+06".
_SEPARATOR_THRESHOLD = 10_000.0


def _fmt(value: Any) -> str:
    """Render a snapshot value as a compact, stable, readable token string.

    Bools become yes/no; sequences are comma-joined; floats use ``%g`` so small
    values stay compact - except large *integral* floats (chip counts, pot
    sizes), which get thousands separators. Without that exception a five
    million chip pot prints as ``5e+06`` in the published manuscript.
    """
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        if value.is_integer() and abs(value) >= _SEPARATOR_THRESHOLD:
            return f"{value:,.0f}"
        return f"{value:g}"
    if isinstance(value, (list, tuple)):
        return ", ".join(_fmt(v) for v in value)
    return str(value)


def generate_variables(config_path: str | Path | None = None) -> dict[str, str]:
    """Compute the full mission ``{{TOKEN}}`` mapping.

    The mapping is a pure function of committed inputs - the config file, the
    package version, and the seeded engine snapshot. It takes no clock
    argument and reads no clock, so calling it twice a day apart returns
    equal mappings.

    Args:
        config_path: override path to ``docs/manuscript/config.yaml``.

    Returns:
        A ``{TOKEN: value}`` mapping, every value a string.
    """
    config = load_mission_config(config_path)
    snap = scenarios.full_snapshot(scenarios.SEED)
    poker = snap["poker"]
    cfr = snap["cfr"]
    icm = snap["icm"]
    laundering = snap["laundering"]
    network = snap["network"]
    routes = snap["routes"]
    poison = snap["poison"]
    opponent = snap["opponent_bayes"]

    variables: dict[str, str] = {
        # identity (from config.yaml)
        "MISSION_TITLE": str(config.get("title", "")),
        "MISSION_SUBTITLE": str(config.get("subtitle", "")),
        "MISSION_VERSION": str(config.get("version", __version__)),
        "MISSION_IDENTITY": str(config.get("film", "casino_royale_2006")),
        "MISSION_CODENAME": str(config.get("codename", "LE CHIFFRE")),
        "MISSION_KEYWORDS": ", ".join(map(str, config.get("keywords", []))),
        "CONCEPT_MODULES": ", ".join(CONCEPT_MODULES),
        "NUM_CONCEPT_MODULES": str(len(CONCEPT_MODULES)),
        "GADGET_NAMES": ", ".join(GADGET_NAMES),
        "NUM_GADGETS": str(len(GADGET_NAMES)),
        "PYTHON_VERSION": f"{sys.version_info.major}.{sys.version_info.minor}",
        "MANUSCRIPT_DATE": manuscript_date(config),
        # poker
        "POKER_HERO": str(poker["hero"]),
        "POKER_BOARD": str(poker["board"]),
        "POKER_RANGE": str(poker["range"]),
        "POKER_OPPONENT_ARCHETYPE": str(poker["opponent_archetype"]),
        "POKER_RANGE_CLASSES": _fmt(poker["range_classes"]),
        "POKER_RANGE_HANDS": _fmt(poker["range_hands"]),
        "POKER_RAISE_MARGIN_PCT": _fmt(poker["raise_margin_pct"]),
        "POKER_EQUITY_PCT": _fmt(poker["equity_pct"]),
        "POKER_BREAK_EVEN_PCT": _fmt(poker["break_even_pct"]),
        "POKER_MARGIN_PCT": _fmt(poker["margin_pct"]),
        "POKER_ACTION": str(poker["action"]),
        "POKER_POT": _fmt(poker["pot"]),
        "POKER_TO_CALL": _fmt(poker["to_call"]),
        # laundering
        "LAUNDER_PLAYERS": _fmt(laundering["num_players"]),
        "LAUNDER_TRANSACTIONS": _fmt(laundering["num_transactions"]),
        "LAUNDER_ALERTS": _fmt(laundering["num_alerts"]),
        "LAUNDER_FLAGGED": _fmt(laundering["launderer_flagged"]),
        "LAUNDER_SCORE": _fmt(laundering["launderer_score"]),
        # extraction routes
        "ROUTE_GRID": _fmt(routes["grid"]),
        "ROUTE_NODES": _fmt(routes["nodes"]),
        "ROUTE_EDGES": _fmt(routes["edges"]),
        "ROUTE_FASTEST_COST": _fmt(routes["fastest_cost"]),
        "ROUTE_FASTEST_ROOF": _fmt(routes["fastest_uses_roof"]),
        "ROUTE_SAFEST_COST": _fmt(routes["safest_cost"]),
        "ROUTE_SAFEST_COST_UNDER_FAST": _fmt(routes["safest_cost_under_fast"]),
        "ROUTE_FASTEST_COST_UNDER_SAFE": _fmt(routes["fastest_cost_under_safe"]),
        # poison
        "POISON_SAMPLES": _fmt(poison["num_samples"]),
        "POISON_SPIKED_INDEX": _fmt(poison["spiked_index"]),
        "POISON_DIGOXIN": _fmt(poison["digoxin_ng_ml"]),
        "POISON_HEART_RATE": _fmt(poison["heart_rate_bpm"]),
        "POISON_POTASSIUM": _fmt(poison["potassium_mmol_l"]),
        "POISON_GRADE": str(poison["toxicity_grade"]),
        "POISON_POSTERIOR": _fmt(poison["posterior"]),
        # cfr
        "CFR_STRENGTHS": _fmt(cfr["strengths"]),
        "CFR_ITERATIONS": _fmt(cfr["iterations"]),
        "CFR_AVG_REGRET": _fmt(cfr["avg_regret"]),
        "CFR_GAME_VALUE": _fmt(cfr["game_value"]),
        "CFR_BLUFF_FREQ": _fmt(cfr["bluff_frequency"]),
        "CFR_VALUE_BET_FREQ": _fmt(cfr["value_bet_frequency"]),
        "CFR_CALL_FREQ": _fmt(cfr["call_frequency"]),
        # icm
        "ICM_PLAYERS": _fmt(icm["players"]),
        "ICM_DECISION": str(icm["decision"]),
        "ICM_CALL_EV": _fmt(icm["call_ev"]),
        "ICM_BUBBLE_FACTOR": _fmt(icm["bubble_factor"]),
        "ICM_LEADER_BUBBLE_FACTOR": _fmt(icm["leader_bubble_factor"]),
        # network
        "NET_COMMUNITIES": _fmt(network["num_communities"]),
        "NET_TOP_CENTRALITY": str(network["top_centrality_player"]),
        "NET_FLAGGED": _fmt(network["launderer_flagged"]),
        "NET_LAUNDERER_RISK": _fmt(network["launderer_risk"]),
        "NET_LAUNDERER_HHI": _fmt(network["launderer_hhi"]),
        # opponent bayes
        "BAYES_ARCHETYPE": str(opponent["archetype"]),
        "BAYES_AGGRESSIVE_POSTERIOR": _fmt(opponent["aggressive_posterior"]),
        "BAYES_PREDICTIVE_RAISE": _fmt(opponent["predictive_raise"]),
        "BAYES_EXPECTED_AGGRESSION": _fmt(opponent["expected_aggression"]),
    }
    return variables


#: Figure links are authored relative to ``docs/manuscript/`` so the maintained
#: source resolves; :func:`resolve_manuscript_tree` rewrites this prefix to be
#: relative to whatever output directory the resolved copy is written to.
_FIGURE_SOURCE_PREFIX = "../../output/figures/"


def resolve_manuscript_tree(
    variables: dict[str, str],
    manuscript_dir: str | Path | None = None,
    output_dir: str | Path | None = None,
) -> tuple[Path, int, list[str]]:
    """Substitute ``{{TOKEN}}`` in each ``[0-9]*.md`` prose section.

    Writes resolved copies to ``output_dir`` (one per source section) and
    returns ``(output_dir, files_written, unresolved_tokens)``. Figure links
    written as ``../../output/figures/...`` (valid from ``docs/manuscript/``)
    are rewritten to be relative to ``output_dir`` so the render root resolves
    them. Unresolved tokens are reported but not fatal so early drafts can be
    inspected; the strict gate lives in the tests.
    """
    src_dir = Path(manuscript_dir) if manuscript_dir else project_root() / "docs/manuscript"
    out_dir = Path(output_dir) if output_dir else project_root() / "output" / "manuscript"
    out_dir.mkdir(parents=True, exist_ok=True)
    figures_prefix = (
        Path(os.path.relpath(project_root() / "output" / "figures", out_dir.resolve())).as_posix()
        + "/"
    )
    written = 0
    unresolved: list[str] = []
    for section in sorted(src_dir.glob("[0-9]*.md")):
        text = section.read_text(encoding="utf-8")
        text = text.replace(_FIGURE_SOURCE_PREFIX, figures_prefix)
        for token, value in variables.items():
            text = text.replace(f"{{{{{token}}}}}", value)
        left_over = _find_tokens(text)
        unresolved.extend(left_over)
        out_dir.joinpath(section.name).write_text(text, encoding="utf-8")
        written += 1
    return out_dir, written, unresolved


#: A token name: SHOUTING_SNAKE_CASE, the shape every key in the mapping uses.
_TOKEN_NAME = re.compile(r"^[A-Z][A-Z0-9_]*$")

#: A single-brace placeholder ``{NAME}`` whose braces are not doubled. The
#: negative look-around is the whole point: ``{{NAME}}`` must not match.
_SINGLE_BRACE = re.compile(r"(?<!\{)\{([^{}]+)\}(?!\})")


def find_malformed_tokens(text: str) -> list[str]:
    """Return single-brace ``{TOKEN}`` placeholders that will never substitute.

    :func:`resolve_manuscript_tree` only replaces ``{{TOKEN}}``. A section that
    writes ``{TOKEN}`` by mistake therefore renders the literal brace text into
    the published manuscript and slips past the unresolved-token gate, which
    only looks for ``{{...}}``. This finds that class of typo.

    Args:
        text: manuscript prose to scan.

    Returns:
        Sorted, de-duplicated names that look like tokens but use single braces.
    """
    found = {
        match.group(1).strip()
        for match in _SINGLE_BRACE.finditer(text)
        if _TOKEN_NAME.match(match.group(1).strip())
    }
    return sorted(found)


def _find_tokens(text: str) -> list[str]:
    """Return the sorted list of ``{{...}}`` placeholders still left in ``text``."""
    found: set[str] = set()
    start = 0
    while True:
        begin = text.find("{{", start)
        if begin < 0:
            break
        end = text.find("}}", begin)
        if end < 0:
            break
        found.add(text[begin + 2 : end].strip())
        start = end + 2
    return sorted(found)
