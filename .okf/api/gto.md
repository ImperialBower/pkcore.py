---
type: API Surface
title: GTO, ranges and solving
description: Combo and range types, pot odds and EV, the Solver, and the Kuhn poker CFR toy.
tags: [api, gto, solver, cfr]
timestamp: 2026-12-27T00:00:00Z
---

# Ranges and combos

| Class | Role |
|---|---|
| `Combo`, `Combos` | A starting-hand combination and a set of them. |
| `Qualifier` | The suitedness/pairing qualifier on a combo. |
| `ComboPairs` | Paired combos for matchup work. |
| `Versus` | A hand against a range. |
| `RangeEquity` | Aggregate equity across a range, preflop through turn. |

# Decision maths

| Class | Role |
|---|---|
| `PotOdds` | Pot odds and breakeven equity for one decision point. `is_profitable(equity)` answers the call/fold question. |
| `Ev` | Expected value. |

# The solver

| Class | Role |
|---|---|
| `SolverConfig` | Solver parameters. `max_iterations` and `target_exploitability` (chips per hand) say when `solve()` stops. `bet_sizings` says which bets are allowed. |
| `BetSize`, `BetSizings` | The action abstraction. The solver plays the river, so only the river sizes count. |
| `Solver` | Runs the solve. |
| `SolverResult` | The output. `root()` gives the strategy. |
| `StrategyNode` | One decision: `player`, `pot`, `actions`, `hands()`, `strategy(hand)`, and `child(index)` for the next one. |
| `ActionFrequencies` | Per-action mixed-strategy frequencies. |

The hero is out of position and acts first. pkcore keeps the solver's tree
private, so `StrategyNode` builds it again from the same config. That is safe
only because the build is deterministic and the node ids agree.

# Equity for several players

| Class | Role |
|---|---|
| `EquityRequest` | 2 to 10 players, each a `Two`, a `Combos` or `None` (unknown). Takes `board`, `dead` and `seed`. |
| `EquityReport` | The answer: `players`, `method` (`Exact` or `MonteCarlo`), `samples`. |
| `PlayerEquity` | One player's `equity`, `win` and `tie`, from 0.0 to 1.0. |

# Kuhn poker

A complete seven-class CFR sandbox: `KuhnCard`, `KuhnAction`, `KuhnHistory`,
`KuhnInfoSet`, `KuhnState`, `KuhnStrategy`, `KuhnCfr`.

Kuhn poker is a three-card toy game with a known analytic solution, so it is the
standard correctness check for a CFR implementation. It is here to validate and
to teach, not to play.

# Examples

`examples/gto.py` runs a range analysis end to end:

```bash
make gto      # KK vs 66+,AJs+,KQs,AJo+,KQo
```

# Related

- [Evaluation](/api/evaluation.md)
- [Table and session](/api/table-session.md)
