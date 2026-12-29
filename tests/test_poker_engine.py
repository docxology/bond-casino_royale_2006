"""Tests for the Texas hold'em game-theory engine (poker_engine.py).

Zero mocks: exact hand-evaluation vectors, exact turn/river equity, seeded
Monte-Carlo, pure pot-odds arithmetic, and opponent-model updates over real
action sequences.

The published showdown oracle (:func:`test_published_showdown_oracle`) is the
single external oracle for poker correctness, and it covers three layers in one
test - measured, not assumed:

* the *equity pipeline* (sampling, runout construction, showdown comparison):
  heads-up preflop AA-vs-KK equity against the published figure (AA wins
  81.71%, ties 0.46% -> 81.94% equity), averaged over all 36 suit combinations;
* the *showdown rules*: seven published completed-board matchups run through the
  same ``monte_carlo_equity`` showdown path, each chosen so a hand-category
  order or kicker rule decides the winner (full house vs flush, quads vs full
  house, straight vs trips, one-pair kicker, two-pair kicker, flush top card,
  wheel straight vs pair);
* the sensitivity boundary: the AA-vs-KK measurement alone is blind to
  category-ranking swaps (both players see the same board, so 6 of 7 injected
  evaluator defects moved it <0.1 point), so the seven showdown matchups close
  that gap. Reinjecting any of the seven evaluator defects turns
  :func:`test_published_showdown_oracle` red 7/7, pinned by the negative
  control :func:`test_published_showdown_oracle_turns_red_under_each_ranking_defect`.

:func:`test_category_ranking_matches_the_published_order` and
:func:`test_within_category_tiebreaks_follow_the_published_kicker_order` remain
the direct ranking and kicker unit oracles on ``evaluate_5``.
"""

from __future__ import annotations

import itertools
import random
import subprocess
import sys
from pathlib import Path

import pytest

from casino_royale_2006 import poker_engine as pe

#: Published heads-up preflop equity for AA vs KK (win 81.71% + half of the
#: 0.46% ties). Source: standard hold'em all-in equity tables (e.g. the
#: pokerstove/twodimes reference matchup grid); registered in
#: ``data/claim_ledger.yaml`` as ``poker_aa_vs_kk_preflop``.
PUBLISHED_AA_VS_KK_EQUITY_PCT = 81.94


# ---------------------------------------------------------------- cards ----
def test_card_rank_and_suit():
    assert pe.card_rank(0) == 2  # 2c
    assert pe.card_suit(0) == 0
    assert pe.card_rank(52 - 1) == 14  # As
    assert pe.card_suit(51) == 3


def test_card_str_and_parse_roundtrip():
    for token in ("As", "Td", "7c", "2h", "Kh", "9s"):
        assert pe.card_str(pe.parse_card(token)) == token


def test_parse_cards():
    cards = pe.parse_cards(["As", "Kd", "7h"])
    assert len(cards) == 3


def test_parse_card_invalid():
    with pytest.raises(ValueError):
        pe.parse_card("A")  # too short
    with pytest.raises(ValueError):
        pe.parse_card("1x")  # bad rank/suit
    with pytest.raises(ValueError):
        pe.parse_card("KsX")  # too long


# ---------------------------------------------------------- hand eval ------
def test_evaluate_straight_flush():
    assert pe.evaluate_5(pe.parse_cards(["As", "Ks", "Qs", "Js", "Ts"])) == (8, (14,))


def test_evaluate_wheel_straight():
    # A-2-3-4-5 straight (mixed suits) is a wheel, high card 5.
    assert pe.evaluate_5(pe.parse_cards(["Ah", "2c", "3d", "4s", "5h"])) == (4, (5,))


def test_evaluate_full_house():
    assert pe.evaluate_5(pe.parse_cards(["As", "Ad", "Ah", "Kc", "Ks"])) == (6, (14, 13))


def test_evaluate_four_of_kind():
    assert pe.evaluate_5(pe.parse_cards(["9s", "9d", "9c", "9h", "2c"])) == (7, (9, 2))


def test_evaluate_flush():
    # five hearts, not a straight
    assert pe.evaluate_5(pe.parse_cards(["Ah", "6h", "8h", "3h", "Kh"])) == (5, (14, 13, 8, 6, 3))


def test_evaluate_two_pair_and_kicker():
    assert pe.evaluate_5(pe.parse_cards(["Qd", "Qs", "7c", "7h", "3s"])) == (2, (12, 7, 3))


def test_evaluate_one_pair_kickers():
    assert pe.evaluate_5(pe.parse_cards(["Td", "Ts", "Kc", "4h", "2s"])) == (1, (10, 13, 4, 2))


def test_evaluate_high_card():
    assert pe.evaluate_5(pe.parse_cards(["Ad", "Kd", "Qc", "8h", "2s"])) == (0, (14, 13, 12, 8, 2))


def test_evaluate_requires_five():
    with pytest.raises(ValueError):
        pe.evaluate_5(pe.parse_cards(["As", "Ks", "Qs", "Js"]))


def test_best_hand_from_seven():
    board = pe.parse_cards(["As", "Ks", "Qs", "Js", "3d"])
    hole = pe.parse_cards(["Ts", "2c"])  # royal flush available
    assert pe.best_hand(board + hole) == (8, (14,))


def test_best_hand_requires_five():
    with pytest.raises(ValueError):
        pe.best_hand(pe.parse_cards(["As", "Ks", "Qs"]))


def test_compare_hands():
    royal = pe.parse_cards(["As", "Ks", "Qs", "Js", "Ts"])
    wheel = pe.parse_cards(["Ah", "2c", "3d", "4s", "5h"])
    assert pe.compare_hands(royal, wheel) == 1
    assert pe.compare_hands(wheel, wheel) == 0
    assert pe.compare_hands(wheel, royal) == -1


def test_category_name_known():
    assert pe.category_name(8) == "straight flush"
    assert pe.category_name(0) == "high card"


# -------------------------------------------------------------- dealing ----
def test_shuffled_deck_deterministic():
    r1 = pe.shuffled_deck(random.Random(5))
    r2 = pe.shuffled_deck(random.Random(5))
    r3 = pe.shuffled_deck(random.Random(6))
    assert r1 == r2
    assert r1 != r3
    assert sorted(r1) == list(range(52))


def test_deal_hands_and_community():
    deck = list(range(52))
    hands = pe.deal_hands(deck, 3)
    assert len(hands) == 3
    assert all(len(h) == 2 for h in hands)
    assert pe.community_cards(deck, 3) == tuple(range(6, 11))


def test_deal_hands_errors():
    with pytest.raises(ValueError):
        pe.deal_hands(pe.FULL_DECK, 0)
    with pytest.raises(ValueError):
        pe.deal_hands(pe.FULL_DECK[:5], 3)  # not enough cards


def test_dead_cards_and_duplicate():
    dead = pe.dead_cards([(0, 1)], (2,))
    assert dead == {0, 1, 2}
    with pytest.raises(ValueError):
        pe.dead_cards([(0, 0)], ())  # duplicate within a hand


# ----------------------------------------------------- exact turn/river ----
def test_exact_equity_turn_river_partitions():
    a = pe.parse_cards(["Ah", "Ad"])
    b = pe.parse_cards(["Kh", "Kd"])
    flop = pe.parse_cards(["2c", "7d", "9h"])
    win_a, tie, win_b = pe.exact_equity_turn_river(a, b, flop)
    assert win_a + tie + win_b == pytest.approx(1.0)
    assert win_a > 0.7  # pocket aces dominate here


def test_exact_equity_turn_river_requires_flop():
    with pytest.raises(ValueError):
        pe.exact_equity_turn_river((0, 1), (2, 3), (4, 5))  # only 2 board cards


# ----------------------------------------------------------- monte carlo ----
def test_monte_carlo_equity_deterministic_and_valid():
    holes = (pe.parse_cards(["Ah", "Ad"]), pe.parse_cards(["Kh", "Kd"]))
    board = pe.parse_cards(["2c", "7d", "9h"])
    r1 = pe.monte_carlo_equity(holes, board, 500, random.Random(1))
    r2 = pe.monte_carlo_equity(holes, board, 500, random.Random(1))
    assert r1 == r2
    win, tie = r1[0]
    assert 0.0 <= win <= 1.0 and 0.0 <= tie <= 1.0
    assert win > 0.5


def test_monte_carlo_equity_multiway():
    holes = (
        pe.parse_cards(["Ah", "Ad"]),
        pe.parse_cards(["Kh", "Kd"]),
        pe.parse_cards(["Qs", "Qc"]),
    )
    results = pe.monte_carlo_equity(holes, (), 500, random.Random(2))
    assert len(results) == 3


def test_monte_carlo_equity_errors():
    with pytest.raises(ValueError):
        pe.monte_carlo_equity(
            (pe.parse_cards(["Ah", "Ad"]), pe.parse_cards(["Kh", "Kd"])), (), 0, random.Random(1)
        )
    with pytest.raises(ValueError):
        pe.monte_carlo_equity(
            (pe.parse_cards(["Ah", "Ad"]),), (), 10, random.Random(1)
        )  # one player


#: The published hold'em hand ranking, weakest to strongest, one concrete
#: five-card example per category. External oracle: the order is the rules of
#: the game, not anything this package derives.
PUBLISHED_HAND_RANKING: tuple[tuple[tuple[str, ...], str], ...] = (
    (("Ad", "Kd", "Qc", "8h", "2s"), "high card"),
    (("Td", "Ts", "Kc", "4h", "2s"), "one pair"),
    (("Qd", "Qs", "7c", "7h", "3s"), "two pair"),
    (("9s", "9d", "9c", "4h", "2s"), "three of a kind"),
    (("Ah", "2c", "3d", "4s", "5h"), "straight"),
    (("Ah", "6h", "8h", "3h", "Kh"), "flush"),
    (("As", "Ad", "Ah", "Kc", "Ks"), "full house"),
    (("9s", "9d", "9c", "9h", "2c"), "four of a kind"),
    (("As", "Ks", "Qs", "Js", "Ts"), "straight flush"),
)


def test_category_ranking_matches_the_published_order():
    """External oracle: the nine categories must order as the rules say.

    One real hand per category, evaluated and then required to be strictly
    increasing in published order. Swap any two category codes in
    ``evaluate_5`` - full house below flush, quads scored as trips, a straight
    scored as a flush - and this goes red immediately. (The AA-vs-KK equity
    measurement alone is blind to most of those; the published showdown
    matchups in :func:`test_published_showdown_oracle` catch them too.)
    """
    values = [pe.evaluate_5(pe.parse_cards(cards)) for cards, _ in PUBLISHED_HAND_RANKING]
    assert [pe.category_name(v[0]) for v in values] == [name for _, name in PUBLISHED_HAND_RANKING]
    for weaker, stronger in itertools.pairwise(values):
        assert weaker < stronger, f"{weaker} should rank below {stronger}"


def test_within_category_tiebreaks_follow_the_published_kicker_order():
    """External oracle: kickers decide, in the published precedence order."""
    better_worse = (
        # flush: A-K-Q-J-9 beats A-K-Q-J-8 (last card decides)
        (("Ah", "Kh", "Qh", "Jh", "9h"), ("Ah", "Kh", "Qh", "Jh", "8h")),
        # flush: the *highest* card decides first, even when every other card
        # is worse. A tiebreak tuple built in ascending order gets this wrong.
        (("Ah", "7h", "5h", "4h", "3h"), ("Ks", "Qs", "Js", "Ts", "8s")),
        # one pair: same pair, higher first kicker wins
        (("Td", "Ts", "Ac", "4h", "2s"), ("Td", "Ts", "Kc", "4h", "2s")),
        # one pair: same pair and first two kickers, last kicker decides
        (("Td", "Ts", "Kc", "4h", "3s"), ("Td", "Ts", "Kc", "4h", "2s")),
        # two pair: same two pairs, kicker decides
        (("Qd", "Qs", "7c", "7h", "Ks"), ("Qd", "Qs", "7c", "7h", "3s")),
        # two pair: higher top pair beats higher kicker
        (("Kd", "Ks", "3c", "3h", "2s"), ("Qd", "Qs", "Jc", "Jh", "As")),
        # straight: higher top card wins (and the wheel is the lowest)
        (("6h", "5c", "4d", "3s", "2h"), ("Ah", "5c", "4d", "3s", "2h")),
    )
    for better, worse in better_worse:
        hi = pe.evaluate_5(pe.parse_cards(better))
        lo = pe.evaluate_5(pe.parse_cards(worse))
        assert hi > lo, f"{better} should beat {worse} (got {hi} vs {lo})"


#: Published completed-board showdown matchups: ``(label, board, hero, villain)``.
#: Each is decided by a published hand-ranking or kicker rule (full house beats
#: flush, quads beat a full house, a straight beats trips, the higher kicker
#: wins, the wheel A-2-3-4-5 is a straight). Every board is complete, so one
#: ``monte_carlo_equity`` call on it is a deterministic showdown through
#: ``best_hand`` - the same showdown path the AA-vs-KK equity oracle exercises.
PUBLISHED_SHOWDOWN_MATCHUPS: tuple[
    tuple[str, tuple[str, ...], tuple[str, ...], tuple[str, ...]], ...
] = (
    ("full house beats flush", ("Kh", "Kd", "7h", "2h", "Qc"), ("Ks", "7c"), ("Ah", "9h")),
    ("quads beat a full house", ("9s", "9d", "9c", "2h", "5d"), ("9h", "4c"), ("2s", "2d")),
    ("straight beats trips", ("3c", "4d", "5s", "Kh", "9c"), ("6h", "7h"), ("Kd", "Ks")),
    ("one-pair kicker decides", ("7s", "7d", "Kc", "4h", "2s"), ("Ad", "Qc"), ("Ac", "Jc")),
    ("two-pair kicker decides", ("9s", "9d", "4c", "4h", "2s"), ("Ad", "Kc"), ("Qc", "3c")),
    ("flush top card decides", ("2h", "4h", "6h", "Kc", "Qd"), ("Ah", "5h"), ("Kh", "Qh")),
    ("wheel straight beats a pair", ("3c", "4d", "5s", "Kh", "9c"), ("Ah", "2d"), ("8d", "8s")),
)

#: The seven injected evaluator defects the unified published oracle must catch
#: (V4): category-order swaps, dropped kickers, an ascending flush tiebreak, and
#: an undetected wheel.
RANKING_DEFECT_IDS: tuple[str, ...] = (
    "full_house_below_flush",
    "quads_as_trips",
    "trips_above_straight",
    "one_pair_kicker_dropped",
    "two_pair_kicker_dropped",
    "ascending_flush_tiebreak",
    "wheel_undetected",
)


def _assert_aa_vs_kk_equity() -> None:
    """Measure AA-vs-KK preflop equity against the published 81.94%.

    Averaged over all 6x6 suit combinations (suit overlap moves a single
    matchup by more than a point, so a single combination is not the published
    number). Seeded, hence deterministic; 200 runouts per matchup gives a
    standard error near 0.46 points, and the +/-2.0 tolerance is ~4 s.e., wide
    enough never to flake. This covers the equity pipeline end to end:
    making ``best_hand`` select the worst five-card subset instead of the best
    drops the measurement to 72.6% and fails here.
    """
    aces = [pe.parse_card("A" + s) for s in pe.SUIT_CHARS]
    kings = [pe.parse_card("K" + s) for s in pe.SUIT_CHARS]
    rng = random.Random(11)
    total_equity = 0.0
    matchups = 0
    for hero in itertools.combinations(aces, 2):
        for villain in itertools.combinations(kings, 2):
            (win, tie), _villain = pe.monte_carlo_equity((hero, villain), (), 200, rng)
            total_equity += win + tie / 2.0
            matchups += 1
    assert matchups == 36
    measured_pct = 100.0 * total_equity / matchups
    assert measured_pct == pytest.approx(PUBLISHED_AA_VS_KK_EQUITY_PCT, abs=2.0), (
        f"measured AA-vs-KK preflop equity {measured_pct:.2f}% is not the "
        f"published {PUBLISHED_AA_VS_KK_EQUITY_PCT}%"
    )


def _assert_published_showdown_matchups() -> None:
    """Each completed-board matchup's published rule winner must win the showdown.

    Runs every matchup through ``monte_carlo_equity`` with a complete five-card
    board (one deterministic showdown), so a failure here is a failure of the
    real ``best_hand`` / showdown path, not of a private helper.
    """
    failures: list[str] = []
    for label, board, hero, villain in PUBLISHED_SHOWDOWN_MATCHUPS:
        parsed_board = pe.parse_cards(board)
        parsed_hero = pe.parse_cards(hero)
        parsed_villain = pe.parse_cards(villain)
        assert len(parsed_board) == 5, label
        assert not (set(parsed_hero) & set(parsed_villain)), label
        assert not ((set(parsed_hero) | set(parsed_villain)) & set(parsed_board)), label
        (hero_win, hero_tie), (villain_win, villain_tie) = pe.monte_carlo_equity(
            (parsed_hero, parsed_villain), parsed_board, 1, random.Random(1)
        )
        if hero_win != 1.0 or hero_tie != 0.0 or villain_win != 0.0 or villain_tie != 0.0:
            failures.append(label)
    assert failures == [], f"published showdown rules violated: {failures}"


def test_published_showdown_oracle():
    """External oracle: AA-vs-KK equity plus seven published showdown matchups.

    One oracle covering both the equity pipeline and the showdown rule set. The
    AA-vs-KK measurement alone is blind to category-ranking swaps (6 of 7
    injected evaluator defects moved it <0.1 point and passed inside its
    tolerance); the seven completed-board matchups run through the same
    ``monte_carlo_equity`` showdown path and are each decided by one published
    rule, so this test alone fails under every one of the seven injected
    evaluator defects (see the negative control below).
    """
    _assert_aa_vs_kk_equity()
    _assert_published_showdown_matchups()


def _defective_evaluate_5(defect: str):
    """Return a copy of ``evaluate_5`` carrying one injected ranking defect."""

    def evaluate_5(cards):
        ranks = [pe.card_rank(c) for c in cards]
        uniq = sorted(set(ranks), reverse=True)
        flush = len({pe.card_suit(c) for c in cards}) == 1
        straight_high: int | None = None
        if len(uniq) == 5:
            if uniq[0] - uniq[4] == 4:
                straight_high = uniq[0]
            elif uniq == [14, 5, 4, 3, 2] and defect != "wheel_undetected":
                straight_high = 5
        if straight_high is not None and flush:
            return (8, (straight_high,))
        if flush:
            if defect == "full_house_below_flush":
                return (6, tuple(uniq))
            if defect == "ascending_flush_tiebreak":
                return (5, tuple(reversed(uniq)))
            return (5, tuple(uniq))
        counts: dict[int, int] = {}
        for r in ranks:
            counts[r] = counts.get(r, 0) + 1
        groups = sorted(((cnt, r) for r, cnt in counts.items()), reverse=True)
        if straight_high is not None:
            return (3 if defect == "trips_above_straight" else 4, (straight_high,))
        cnt0, rank0 = groups[0]
        cnt1, rank1 = groups[1]
        if cnt0 == 4:
            return (3, (rank0, rank1)) if defect == "quads_as_trips" else (7, (rank0, rank1))
        if cnt0 == 3 and cnt1 == 2:
            house = (
                (5, (rank0, rank1)) if defect == "full_house_below_flush" else (6, (rank0, rank1))
            )
            return house
        if cnt0 == 3:
            kickers = tuple(r for r in uniq if r != rank0)
            return (4 if defect == "trips_above_straight" else 3, (rank0, *kickers))
        if cnt0 == 2 and groups[1][0] == 2:
            if defect == "two_pair_kicker_dropped":
                return (2, (rank0, rank1))
            return (2, (rank0, rank1, groups[2][1]))
        if cnt0 == 2:
            kickers = tuple(r for r in uniq if r != rank0)
            return (1, (rank0,)) if defect == "one_pair_kicker_dropped" else (1, (rank0, *kickers))
        return (0, tuple(uniq))

    return evaluate_5


def test_published_showdown_oracle_turns_red_under_each_ranking_defect(monkeypatch):
    """Negative control for V4: each of the seven injected defects fails the oracle.

    Replaces ``pe.evaluate_5`` with a copy carrying one defect at a time, then
    runs the whole ``test_published_showdown_oracle`` through the real
    ``best_hand`` / ``monte_carlo_equity`` showdown path. All seven defects
    must make that oracle test fail - including the ones measured to slip past
    its AA-vs-KK equity check alone.
    """
    assert len(RANKING_DEFECT_IDS) == len(set(RANKING_DEFECT_IDS)) == 7
    assert len(PUBLISHED_SHOWDOWN_MATCHUPS) == 7
    for defect in RANKING_DEFECT_IDS:
        monkeypatch.setattr(pe, "evaluate_5", _defective_evaluate_5(defect))
        with pytest.raises(AssertionError, match="published showdown rules violated"):
            test_published_showdown_oracle()
        monkeypatch.undo()


# --------------------------------------------------------- equity vs range ----
def test_equity_vs_range_positive_and_deterministic():
    hole = pe.parse_cards(["Kh", "Kc"])
    board = pe.parse_cards(["As", "7h", "2d"])
    dead = set(hole) | set(board)
    rng = random.Random(3)
    opps = list(pe.iter_opponent_hands(tuple(sorted(pe.RANGE_ARCHETYPES["tight"])), dead, rng, 8))
    e1 = pe.equity_vs_range(hole, opps, board, 200, random.Random(4))
    e2 = pe.equity_vs_range(hole, opps, board, 200, random.Random(4))
    assert e1 == e2
    assert 0.0 < e1 < 1.0


def test_equity_vs_range_empty_range():
    with pytest.raises(ValueError):
        pe.equity_vs_range((0, 1), [], (), 100, random.Random(1))


def test_partial_range_pass_reaches_the_whole_loose_range() -> None:
    classes = tuple(sorted(pe.range_for_archetype("loose-aggressive")))
    dead = set(pe.parse_cards(("Kh", "Kc", "As", "7h", "2d")))
    seen = set()
    for seed in range(20):
        hands = list(pe.iter_opponent_hands(classes, dead, random.Random(seed), 24))
        labels = {pe.starting_hand_class(hand) for hand in hands}
        assert len(hands) == len(labels) == 24
        assert all(set(hand).isdisjoint(dead) for hand in hands)
        seen.update(labels)
    assert seen == set(classes)


def test_range_passes_keep_multiplicities_and_are_repeatable() -> None:
    classes = ["AA", "AKs", "AKo", "AA"]
    original = classes.copy()
    hands = list(pe.iter_opponent_hands(classes, set(), random.Random(17), 8))
    assert classes == original
    assert hands == list(pe.iter_opponent_hands(classes, set(), random.Random(17), 8))
    assert len(hands) == 8
    for start in (0, 4):
        labels = [pe.starting_hand_class(hand) for hand in hands[start : start + 4]]
        assert sorted(labels) == sorted(original)


def test_range_with_no_drawable_class_terminates() -> None:
    # Bound the regression even if a forward-only retry loop is reintroduced.
    program = """
import random
from casino_royale_2006.poker_engine import FULL_DECK, iter_opponent_hands

for classes in ((), ("AA", "AKs", "AKo")):
    assert list(iter_opponent_hands(classes, set(FULL_DECK), random.Random(1), 2)) == []
"""
    subprocess.run(
        [sys.executable, "-B", "-c", program],
        cwd=Path(__file__).resolve().parents[1] / "src",
        timeout=10,
        check=True,
    )


def test_iter_opponent_hands_respects_dead():
    hole = pe.parse_cards(["As", "Ad"])
    dead = set(hole)
    rng = random.Random(1)
    hands = list(pe.iter_opponent_hands(("AKs",), dead, rng, 5))
    assert len(hands) == 5
    for hand in hands:
        assert set(hand).isdisjoint(dead)  # no dead/hole cards reused


# ------------------------------------------------------------ pot odds -----
def test_pot_odds_functions():
    assert pe.pot_odds_ratio(500.0, 100.0) == 5.0
    assert pe.break_even_equity(4.0, 1.0) == pytest.approx(0.2)
    # EV of a 60% equity call into 4:1 pot is strongly positive
    assert pe.ev_of_call(0.6, 4.0, 1.0) == pytest.approx(2.0)
    assert pe.equity_margin(0.3, 4.0, 1.0) == pytest.approx(0.1)


def test_pot_odds_errors():
    with pytest.raises(ValueError):
        pe.pot_odds_ratio(-1.0, 1.0)
    with pytest.raises(ValueError):
        pe.pot_odds_ratio(4.0, 0.0)
    with pytest.raises(ValueError):
        pe.ev_of_call(1.5, 4.0, 1.0)
    with pytest.raises(ValueError):
        pe.break_even_equity(4.0, -1.0)


def test_recommend_action_branches():
    # Low equity -> fold
    assert pe.recommend_action(4.0, 1.0, 0.05) == "fold"
    # Healthy margin -> raise
    assert pe.recommend_action(4.0, 1.0, 0.6) == "raise"
    # Between thresholds -> call
    assert pe.recommend_action(4.0, 1.0, 0.3) == "call"
    # Exact-at-fold boundary with custom fold_margin
    assert pe.recommend_action(4.0, 1.0, 0.2, raise_margin=0.5, fold_margin=0.2) == "fold"


# -------------------------------------------------------- opponent model ----
def test_opponent_model_updates_and_metrics():
    model = pe.OpponentModel(name="LeChiffre")
    for action in ("raise", "raise", "bet", "call", "fold", "call"):
        model.update(action)
    assert model.hands_seen == 6
    assert model.raises == 2 and model.bets == 1 and model.calls == 2 and model.folds == 1
    assert model.vpip == pytest.approx(5 / 6)
    assert model.aggression_factor == pytest.approx(3 / 2)
    assert model.archetype() == "loose-aggressive"


def test_opponent_model_unknown_action():
    model = pe.OpponentModel(name="x")
    with pytest.raises(ValueError):
        model.update("allin")


def test_opponent_model_zero_calls_aggression():
    model = pe.OpponentModel(name="e")
    model.update("raise")
    model.update("bet")
    assert model.aggression_factor == 2.0


def test_opponent_model_passive_archetype():
    model = pe.OpponentModel(name="p")
    model.update("call")
    model.update("fold")
    model.update("fold")
    model.update("fold")
    assert model.archetype() == "tight-passive"


def test_opponent_model_empty_vpip():
    assert pe.OpponentModel(name="x").vpip == 0.0


# ------------------------------------------------------------- ranges -------
def test_starting_hand_class():
    assert pe.starting_hand_class(pe.parse_cards(["Ah", "Ad"])) == "AA"
    assert pe.starting_hand_class(pe.parse_cards(["As", "Ks"])) == "AKs"
    assert pe.starting_hand_class(pe.parse_cards(["As", "Kd"])) == "AKo"


def test_range_archetype_keys_and_raise_margins():
    assert set(pe.RANGE_ARCHETYPES) == {"tight", "loose"}
    assert pe.recommended_raise_margin("loose-passive") == 0.06
    assert pe.recommended_raise_margin("loose-aggressive") == 0.10
    assert pe.recommended_raise_margin("tight-aggressive") == 0.14
    assert pe.recommended_raise_margin("tight-passive") == 0.10


def test_archetype_range_map_covers_every_label_archetype_can_emit():
    """The label vocabulary and the range-selection table must not drift apart.

    ``archetype()`` builds its label from two binary splits; this enumerates
    both splits over real ``OpponentModel`` histories and requires the mapping
    table to have an entry for each label actually produced.
    """
    histories = {
        "loose-aggressive": ("raise", "raise", "call"),
        "loose-passive": ("call", "call", "call"),
        "tight-passive": ("call", "fold", "fold", "fold"),
        "tight-aggressive": ("raise", "fold", "fold", "fold"),
    }
    produced = set()
    for expected_label, actions in histories.items():
        model = pe.OpponentModel(name="x")
        for action in actions:
            model.update(action)
        assert model.archetype() == expected_label
        produced.add(model.archetype())
    assert produced == set(pe.ARCHETYPE_RANGE_KEYS)
    assert set(pe.ARCHETYPE_RANGE_KEYS.values()) == set(pe.RANGE_ARCHETYPES)


def test_range_for_archetype_selects_the_matching_range():
    assert pe.range_key_for_archetype("loose-aggressive") == "loose"
    assert pe.range_key_for_archetype("tight-passive") == "tight"
    assert pe.range_for_archetype("loose-passive") is pe.RANGE_ARCHETYPES["loose"]
    assert pe.range_for_archetype("tight-aggressive") is pe.RANGE_ARCHETYPES["tight"]
    # The two ranges are genuinely different, so selection is observable.
    assert pe.RANGE_ARCHETYPES["loose"] > pe.RANGE_ARCHETYPES["tight"]


def test_unknown_archetype_is_rejected_everywhere():
    for func in (pe.range_key_for_archetype, pe.range_for_archetype, pe.recommended_raise_margin):
        with pytest.raises(KeyError):
            func("maniac")


def test_raise_margin_changes_the_recommended_action():
    """The archetype-driven margin must be capable of flipping the decision.

    Equity margin here is exactly 0.10: above the loose-passive threshold
    (0.06 -> raise), below the tight-aggressive one (0.14 -> call). If
    ``recommend_action`` ignored ``raise_margin`` both lines would agree.
    """
    pot, to_call, equity = 4.0, 1.0, 0.30
    assert pe.equity_margin(equity, pot, to_call) == pytest.approx(0.10)
    loose = pe.recommended_raise_margin("loose-passive")
    tight = pe.recommended_raise_margin("tight-aggressive")
    assert pe.recommend_action(pot, to_call, equity, raise_margin=loose) == "raise"
    assert pe.recommend_action(pot, to_call, equity, raise_margin=tight) == "call"


# ------------------------------------------------- range sampling fidelity ----
def test_offsuit_range_hands_never_share_a_suit():
    """Negative control for the offsuit sampling defect (round-2).

    An \"offsuit\" starting-hand class (``AKo``, ``AQo``, ``KQo``, ``AJo``)
    is defined by holding two cards of *different* suits. The old sampler chose
    the low card independently of the high card's suit, so roughly 25% of the
    hands drawn for an offsuit class were actually suited (AKs masquerading as
    AKo) - silently tilting the opponent range and the equity it prices toward
    suited hands. Every drawn pair must keep distinct suits, across many seeds
    and over the dead-card-full canonical board.
    """
    hole = pe.parse_cards(["Kh", "Kc"])
    board = pe.parse_cards(["As", "7h", "2d"])
    dead = set(hole) | set(board)
    offsuit_classes = ("AKo", "AQo", "KQo", "AJo")
    seen = 0
    for i in range(60):
        rng = random.Random(i)
        for hand in pe.iter_opponent_hands(offsuit_classes, dead, rng, 4):
            assert pe.card_suit(hand[0]) != pe.card_suit(hand[1]), (
                f"offsuit class drew a same-suit pair {pe.card_str(hand[0])}"
                f"{pe.card_str(hand[1])} - range fidelity broken"
            )
            seen += 1
    assert seen > 0


def test_exact_equity_records_ties_on_a_paired_flop():
    """The exact turn/river enumerator must count tied runouts.

    When the flop pairs and both players hold the same rank for the kicker,
    most runouts leave both with the identical best hand (pair of the board,
    ace kicker) - so ``exact_equity_turn_river`` should report a non-zero tie
    fraction. This pins the previously-uncovered tie branch of the equity
    partition.
    """
    a = pe.parse_cards(["As", "Jd"])
    b = pe.parse_cards(["Ac", "Jc"])  # board kickers cancel on every runout
    flop = pe.parse_cards(["9d", "9c", "2h"])
    win_a, tie, win_b = pe.exact_equity_turn_river(a, b, flop)
    assert win_a + tie + win_b == pytest.approx(1.0)
    assert tie > 0.0


def test_exact_equity_turn_river_rejects_duplicate_cards():
    with pytest.raises(ValueError):
        pe.exact_equity_turn_river(
            pe.parse_cards(["Ah", "Kd"]),
            pe.parse_cards(["Kh", "Kc"]),
            pe.parse_cards(["Ah", "2c", "3c"]),
        )


def test_monte_carlo_equity_rejects_board_longer_than_five():
    with pytest.raises(ValueError):
        pe.monte_carlo_equity(
            (pe.parse_cards(["Ah", "Kh"]), pe.parse_cards(["Qd", "Qs"])),
            pe.parse_cards(["2c", "3d", "4h", "5s", "7c", "8d"]),
            10,
            random.Random(1),
        )


def test_equity_vs_range_samples_at_least_one_runout_per_hand():
    hole = pe.parse_cards(["Ah", "Kh"])
    opps = (pe.parse_cards(["Qd", "Qs"]), pe.parse_cards(["Jd", "Js"]))
    # 1 simulation across 2 opponent hands: run = 1 // 2 = 0, clamped up to 1.
    first = pe.equity_vs_range(hole, opps, (), 1, random.Random(5))
    second = pe.equity_vs_range(hole, opps, (), 1, random.Random(5))
    assert first == second
    assert 0.0 <= first <= 1.0


def test_cards_for_class_returns_none_for_each_undrawable_case():
    rng = random.Random(7)
    # pair class: only one ace left live
    three_dead_aces = {pe.parse_card(c) for c in ("Ac", "Ad", "Ah")}
    assert pe._cards_for_class("AA", three_dead_aces, rng) is None
    # high/low rank exhausted: no king left live for AKo
    all_kings = {pe.parse_card("K" + s) for s in pe.SUIT_CHARS}
    assert pe._cards_for_class("AKo", all_kings, rng) is None
    # suited class: no suit has both ranks live (clubs/diamonds lost the ace,
    # hearts/spades lost the king)
    no_common_suit = {pe.parse_card(c) for c in ("Ac", "Ad", "Kh", "Ks")}
    assert pe._cards_for_class("AKs", no_common_suit, rng) is None
    # offsuit class: the only live ace and the only live king share one suit
    one_suited_pair = {pe.parse_card(c) for c in ("As", "Ad", "Ac", "Kc", "Kd", "Ks")}
    assert pe._cards_for_class("AKo", one_suited_pair, rng) is None


def test_iter_opponent_hands_skips_blocked_classes_on_every_pass() -> None:
    three_dead_aces = {pe.parse_card(c) for c in ("Ac", "Ad", "Ah")}
    rng = random.Random(7)
    hands = list(pe.iter_opponent_hands(("AA", "KK"), three_dead_aces, rng, 3))
    assert [pe.starting_hand_class(hand) for hand in hands] == ["KK"] * 3


def test_offsuit_sampler_considers_every_live_combination() -> None:
    # Only As-Kh is legal. Choosing Ah first would falsely block the whole class.
    live = set(pe.parse_cards(("Ah", "As", "Kh")))
    dead = set(pe.FULL_DECK) - live
    rng = random.Random(7)
    assert {pe._cards_for_class("AKo", dead, rng) for _ in range(16)} == {
        pe.parse_cards(("As", "Kh"))
    }


def test_ev_of_call_validation_errors():
    with pytest.raises(ValueError):
        pe.ev_of_call(0.5, -1.0, 10.0)
    with pytest.raises(ValueError):
        pe.ev_of_call(0.5, 100.0, 0.0)
