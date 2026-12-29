"""Tests for the tournament Independent Chip Model (icm.py)."""

from __future__ import annotations

import random

import pytest

from casino_royale_2006 import icm


def test_exact_icm_heads_up_linear():
    # Heads-up ICM is linear: eq_i = last_prize + (s_i/total)*(top-last).
    stacks, prizes = (1000, 3000), (70.0, 30.0)
    expected = 30.0 + (1000 / 4000) * 40.0
    assert icm.exact_icm_equity(stacks, prizes, 0) == pytest.approx(expected)


def test_exact_icm_equal_stacks_equal_equity():
    stacks, prizes = (1000, 1000, 1000), (50.0, 30.0, 20.0)
    e0 = icm.exact_icm_equity(stacks, prizes, 0)
    e2 = icm.exact_icm_equity(stacks, prizes, 2)
    assert e0 == pytest.approx(e2)
    # Equal three-way with prizes 50/30/20: each has 1/3 chance of each? No -
    # just assert the average of all three equals the mean prize (33.33).
    avg = sum(icm.exact_icm_equity(stacks, prizes, i) for i in range(3)) / 3
    assert avg == pytest.approx(sum(prizes) / 3)


def test_exact_icm_validation():
    with pytest.raises(ValueError):
        icm.exact_icm_equity((), (50.0, 30.0), 0)
    with pytest.raises(ValueError):
        icm.exact_icm_equity((-5, 100), (50.0, 30.0), 0)
    with pytest.raises(ValueError):
        icm.exact_icm_equity((0, 0), (50.0, 30.0), 0)
    with pytest.raises(ValueError):
        icm.exact_icm_equity((100, 100), (50.0, 30.0), 5)


def test_monte_carlo_icm_deterministic_and_close():
    stacks, prizes = (4000, 3000, 1500, 500), (50.0, 30.0, 20.0)
    exact = icm.exact_icm_equity(stacks, prizes, 1)
    mc = icm.monte_carlo_icm(stacks, prizes, 1, 30000, random.Random(7))
    assert mc == icm.monte_carlo_icm(stacks, prizes, 1, 30000, random.Random(7))
    assert mc == pytest.approx(exact, abs=0.5)


def test_monte_carlo_icm_validation():
    with pytest.raises(ValueError):
        icm.monte_carlo_icm((100, 100), (50.0, 30.0), 0, 0, random.Random(1))
    with pytest.raises(ValueError):
        icm.monte_carlo_icm((), (50.0, 30.0), 0, 10, random.Random(1))


def test_bubble_factor_heads_up_is_one():
    # Heads-up ICM is linear, so the insurance quotient is exactly 1.
    assert icm.bubble_factor((3000, 1000), (70.0, 30.0), 1) == pytest.approx(1.0, abs=1e-6)


def test_bubble_factor_squeeze():
    stacks, prizes = (4000, 3000, 1500, 500), (50.0, 30.0, 20.0)
    short_bf = icm.bubble_factor(stacks, prizes, 3)
    assert short_bf > 1.0  # on the bubble, risking chips is -EV in equity terms
    leader_bf = icm.bubble_factor(stacks, prizes, 0)
    assert leader_bf > short_bf  # the chip leader risks the most prize equity


def test_bubble_factor_validation():
    stacks, prizes = (4000, 3000, 1500, 500), (50.0, 30.0, 20.0)
    with pytest.raises(ValueError):
        icm.bubble_factor(stacks, prizes, 3, all_in_amount=99999)  # > stack
    # A zero-stack (already-busted) player cannot have a bubble factor.
    with pytest.raises(ValueError):
        icm.bubble_factor((0, 1000, 1000), (50.0, 30.0, 20.0), 0)


def test_icm_call_ev_and_decision_heads_up():
    stacks, prizes = (1000, 1000), (100.0, 0.0)
    # A fair all-in splits the only prize in expectation. Break-even calls stand.
    assert icm.icm_call_ev(stacks, prizes, 0, 1000, 0.5, 2000) == 0.0
    assert icm.icm_decision(stacks, prizes, 0, 1000, 0.5, 2000) == "call"
    assert icm.icm_call_ev(stacks, prizes, 0, 1000, 0.9, 2000) == pytest.approx(40.0)
    assert icm.icm_decision(stacks, prizes, 0, 1000, 0.4, 2000) == "fold"


def test_call_outcomes_transfer_chips_only_between_caller_and_largest_opponent():
    # The caller is in the middle and the largest stack is last.
    stacks = [800, 200, 1000]
    win, loss = icm._call_stacks(stacks, 1, to_call=50, pot_after_call=150)
    assert win == [800, 300, 900]
    assert loss == [800, 150, 1050]
    assert stacks == [800, 200, 1000]
    assert sum(win) == sum(loss) == sum(stacks)
    prizes = (70.0, 30.0)
    fold = icm.exact_icm_equity(stacks, prizes, 1)
    for probability, outcome in ((1.0, win), (0.0, loss)):
        ev = icm.icm_call_ev(stacks, prizes, 1, 50, probability, 150)
        assert ev == pytest.approx(icm.exact_icm_equity(outcome, prizes, 1) - fold)


def test_call_ev_matches_bubble_finish_order_probabilities():
    # Enumerating paid finish orders for the fold, win and loss stacks gives
    # prize equities 8.6904761905, 22.9294892957 and 2.0444366526 respectively.
    stacks, prizes = (4000, 3000, 1500, 500), (50.0, 30.0, 20.0)
    ev = icm.icm_call_ev(stacks, prizes, 3, 400, 0.30, 1800)
    assert ev == pytest.approx(-0.3805237449)
    assert icm.icm_decision(stacks, prizes, 3, 400, 0.30, 1800) == "fold"
    assert icm.icm_decision(stacks, prizes, 3, 400, 0.32, 1800) == "call"


def test_call_with_no_chips_at_risk_does_not_change_equity():
    assert icm.icm_call_ev((100, 100), (50.0, 25.0), 1, 0, 0.5, 0) == 0.0


def test_icm_call_ev_monotonic_in_win_prob():
    stacks, prizes = (2000, 1000, 1000), (100.0, 60.0, 30.0)
    values = [icm.icm_call_ev(stacks, prizes, 0, 200, wp, 400) for wp in (0.2, 0.5, 0.8)]
    assert values[0] < values[1] < values[2]


def test_icm_call_ev_validation():
    stacks, prizes = (1000, 1000), (100.0, 0.0)
    with pytest.raises(ValueError):
        icm.icm_call_ev(stacks, prizes, 0, 1500, 0.5, 2000)  # to_call > stack
    with pytest.raises(ValueError, match="win_prob"):
        icm.icm_call_ev(stacks, prizes, 0, 100, 1.5, 200)
    with pytest.raises(ValueError, match="opponent"):
        icm.icm_call_ev((100,), prizes, 0, 10, 0.5, 20)
    with pytest.raises(ValueError, match="pot_after_call"):
        icm.icm_call_ev(stacks, prizes, 0, 100, 0.5, 99)
    with pytest.raises(ValueError, match="opponent"):
        icm.icm_call_ev((100, 80, 60), prizes, 0, 50, 0.5, 131)


# ------------------------------------------------- round-2 edge regressions ----
def test_bubble_factor_tolerates_a_field_with_a_busted_short_stack():
    """Negative control: an all-in probe must not crash on a multi-busted state.

    ``bubble_factor`` busts the all-in loser to zero in its squeeze probe. If
    the field already contains another zero-stack player, the exact ICM
    recursion reaches a surviving set with *zero total chips* and the old code
    divided by zero. A 3-player field with one already-busted short stack must
    price the leader's squeeze without raising.
    """
    # player 0 (stack 10) risks 10 against a 1-chip opponent while player 2 is
    # already busted (0). Exactly zero stacks appear together only inside the
    # win/lose probes, which used to crash with ZeroDivisionError.
    factor = icm.bubble_factor((10, 1, 0), (20.0, 0.0, 0.0), 0)
    assert factor == factor  # finite (not NaN) - would have raised before the fix
    assert factor > 0.0


def test_exact_icm_shares_the_next_prize_over_a_zero_stack_mass():
    """A surviving mass of all-busted players splits the next prize equally.

    When the recursion reaches a set of survivors holding no chips at all, the
    next place cannot be decided by chip share, so the prize is shared equally
    among them (rather than dividing by zero). A two-player all-zero sub-call
    reached through a valid outer state must produce a finite, shared amount.
    """
    # 3 players: the chip leader (20) plus two already-busted zeros. Asked for
    # the leader's equity the recursion touches (20,0) and (0,0) states.
    eq = icm.exact_icm_equity((20, 0, 0), (20.0, 0.0, 0.0), 0)
    assert eq == pytest.approx(20.0)
    # The two busted players are each due half of nothing further - the shared
    # next prize of 0 is fine, but the *mechanism* must not raise.
    eq_bust = icm.exact_icm_equity((20, 0, 0), (20.0, 0.0, 0.0), 1)
    assert eq_bust == 0.0


def test_bubble_factor_returns_inf_when_doubling_cannot_grow_equity():
    """When the prize pool is already flat, the squeeze quotient is infinite.

    Heads-up with both places paying 50/50, the leader's equity cannot rise by
    doubling (he is already guaranteed to win it all either way), so
    ``gain -> 0`` and the bubble factor is ``inf`` - the documented
    ``cannot-be-profitable`` edge, not a crash.
    """
    assert icm.bubble_factor((1000, 1), (50.0, 50.0), 0) == float("inf")


def test_exact_icm_validation_rejects_empty_prizes():
    with pytest.raises(ValueError):
        icm.exact_icm_equity((10, 5), (), 0)


def test_exact_icm_zero_equity_once_the_prize_slice_is_exhausted():
    # Three players but one prize: any elimination sends the recursion into
    # an empty prize slice, where the remaining field is worth zero.
    assert icm.exact_icm_equity((10, 20, 30), (100.0,), 0) == pytest.approx(100.0 * 10 / 60)


def test_monte_carlo_icm_zero_stack_tail_covers_loop_exhaustion_and_last_prize():
    # stacks (0, 0, 10): the positive stack is always eliminated first. The
    # zero-stack pair then has total_chips == 0, so the chip-draw loop falls
    # through without a break, and player 0 is the last survivor that collects
    # the final remaining prize after the while loop.
    result = icm.monte_carlo_icm((0, 0, 10), (100.0, 50.0, 25.0), 0, 5, random.Random(1))
    assert result == pytest.approx(25.0)


def test_icm_call_ev_rejects_negative_pot_after_call():
    with pytest.raises(ValueError):
        icm.icm_call_ev((100, 100), (100.0, 50.0), 0, 10, 0.5, -1)
