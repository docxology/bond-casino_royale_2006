# Results {#sec:results}

All results are computed live from the engines on the canonical scenario in
`src/casino_royale_2006/scenarios.py` (fixed seed, deterministic RNG).
The manuscript generator fills in the poker and tournament results.

## The felt: equity, price, and decision

On the flop `{{POKER_BOARD}}`, the hero holds `{{POKER_HERO}}`.
Le Chiffre's observed **{{POKER_OPPONENT_ARCHETYPE}}** tendencies select the
`{{POKER_RANGE}}` range. The estimated win probability is
**{{POKER_EQUITY_PCT}}%** against a pot-odds break-even of
**{{POKER_BREAK_EVEN_PCT}}%** (pot {{POKER_POT}}, call {{POKER_TO_CALL}}).
The margin is **{{POKER_MARGIN_PCT}}** percentage points. The model compares
it with a raise threshold of {{POKER_RAISE_MARGIN_PCT}} percentage points
and recommends **{{POKER_ACTION}}**. Figure [@fig:poker] compares the two
probabilities.

![Poker decision: hero equity vs. pot-odds break-even with the resulting
action.](../../output/figures/poker_decision.png){#fig:poker}

## The capital: chip-flow laundering

The scanner ingests **41** chip movements across
**8** players, including the one planted smurfer. It raises
**1** alert(s); the planted launderer is caught
(**yes**) with a composite score of **2**,
accumulated from structuring + velocity dimensions rather than any single
transfer — the structural, not transactional, signature of the laundered
stake.

## The terrain: parkour extraction route

On the `6×6` city quarter (**72** nodes,
**312** directed edges) the planner is run twice, under two
different objective functions. The *fastest* (speed-weighted) solve short-cuts
across the rooftops (uses rooftops: **yes**); the *safest*
(risk-weighted) solve stays on the ground.

Their headline costs — **36.53** and
**15.31** — are *not* comparable: each is measured under its
own weighting, so the smaller number does not mean the cheaper route. Priced
under one objective at a time, the ordering is unambiguous. Under the speed
weighting the rooftop route costs **36.53** against the ground
route's **103.39**; under the risk weighting the
ground route costs **15.31** against the rooftop route's
**17.95**. Each route is optimal only under its own
objective, which is the film's trade-off stated exactly: the roof is faster,
the street is safer, and no single number ranks them.

## The martini: digitalis triage

From a tray of **5** samples, the triage isolates the spiked
glass at **3**, reading **4.5** ng/mL
digoxin, heart rate 42.4 bpm, potassium
6.62 mmol/L — a **severe** toxicity with a Bayesian
posterior of **0.95**. Figure [@fig:digitalis] shows the
monogram-style toxicity curve used to place such a panel.

![Digitalis toxicity score vs. serum digoxin concentration with the severity
grade bands shaded.](../../output/figures/digitalis_curve.png){#fig:digitalis}

## The solve: CFR river-toy equilibrium

CFR on the toy game converges to an average regret of **0.001**
after **300** iterations, giving a game value of
**0.0974**. The equilibrium is *polar*, the classic shape behind
modern solver-based play: the out-of-position player bets the very top of
his range for value (**0.9983**) and bluffs near the very
bottom (**0.9831**), while the in-position caller calls the middle
of his range (**0.7805**). Figure [@fig:cfr] shows regret decaying
toward zero across the solve.

![CFR average counterfactual regret vs. iteration, decaying toward the Nash
equilibrium.](../../output/figures/cfr_convergence.png){#fig:cfr}

## The freezeout: Independent Chip Model

On the {{ICM_PLAYERS}}-player bubble, the short stack's bubble factor is
**{{ICM_BUBBLE_FACTOR}}** and the chip leader's is
**{{ICM_LEADER_BUBBLE_FACTOR}}**. Calling changes the short stack's
expected prize equity by **{{ICM_CALL_EV}}** relative to folding.
The model recommends **{{ICM_DECISION}}**. Figure [@fig:icm] compares
bubble factors across starting stacks.

![ICM bubble factor by start stack on the 4-player, 3-paid freezeout,
demonstrating the prize-equity squeeze.](../../output/figures/icm_bubble.png){#fig:icm}

## The capital again: network-level laundering

The structural detector needs no single suspicious transfer: across the
canonical flow it computes **1** trading community and
flags the launderer specifically (**yes**), giving him a
composite network risk of **0.98** at HHI concentration
**1** (everything moving through one counterparty), while
the collection account ranks highest on PageRank centrality
(P8). It agrees with — but is independent of — the
typology detector.

## The read: Bayesian opponent archetype

From Le Chiffre's observed action history, the model infers an archetype of
**loose-aggressive** with a **0.986** posterior
mass on aggressive archetypes, an expected aggression rate of
**0.646**, and a predictive raise probability of
**0.38** — a quantified read of the adversary rather
than a bare action count.
