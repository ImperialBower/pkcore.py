---
type: Playbook
title: Upgrading the pkcore dependency
description: What to check when bumping pkcore, plus the records of the 0.11.0, 0.25.1, 0.26.0, 0.27.1, 0.28.1, 0.29.1 and 0.31.0 upgrades.
tags: [upgrade, dependency, pkcore, changelog]
timestamp: 2027-01-01T00:00:00Z
---

# The checklist

A green build is **not** sufficient evidence that an upgrade is safe. Upstream
`pkcore` ships changes in three flavours, and only one of them fails to compile.

1. **Read upstream's changelog first.** It is vendored in the cargo registry:
   `~/.cargo/registry/src/*/pkcore-<version>/CHANGELOG.md`. Read every section
   between the old version and the new one.
2. **Compile breaks** — the build tells you. Fix them.
3. **Silent behaviour changes** — nothing fails. Grep `src/` for the affected
   upstream path and decide whether this wrapper reaches it. These are the
   dangerous ones.
4. **Feature-flag changes** — check `Cargo.toml`'s `features = [...]` list
   against upstream's new defaults.
5. **Deprecations** — grep `src/` for the deprecated names.
6. **New APIs** — note what is now available but unwrapped, so the gap is
   visible instead of forgotten.

To take a new patch with no change to `Cargo.toml`, run `cargo update -p pkcore`.
`Cargo.lock` is committed, so nothing else brings one in. The checklist applies
to a patch too: 0.26.1 changed results.

Then run `make ayce` and record the result in `CHANGELOG.md` under a heading
named for the new version — see [the changelog rule](/decisions/changelog-heading.md).

# Record: 0.29.1 → 0.31.0

No compile breaks, and no changed results.

| Upstream change | Effect here |
|---|---|
| `Pluribus::try_from(&Table)` exports only the latest hand, small blind first (0.30.0) | None. `Pluribus` is wrapped for reading only. |
| `Streets::from_event_log` gives only the latest hand (0.30.0) | None. Hand histories are not wrapped. |
| New error case `StateLimitReached` (0.31.0) | None. Only `GameSize` gives it, and that is not wrapped. |

**Available, not wrapped:** `table()` on the sampling solvers, which shows their
regrets (0.30.0). `LadderGame`, `GameSize`, `Matchup` and `Solvability`, which
compare small poker games (0.31.0).

# Record: 0.28.1 → 0.29.1

No compile breaks. The changed results all come from 0.28.4.

| Upstream change | Effect here |
|---|---|
| Ranges such as `42`, `43+`, `K2s+`, `QJ+` and `K9s-K6s` give the right hands; ends that do not match are an error (0.28.4) | **Reaches us, silently**, through `Combos.parse` and all that takes a `Combos`. Pinned by `TestRanges`. |
| Sampled odds with two or more ranges, or a random seat before a range (0.28.4) | **Reaches us, silently**, through `EquityRequest`. Pinned by `test_sampled_odds_with_two_ranges`. |
| `Dealer` refuses `Ready` during a hand; an ante can take a blind's last chip (0.28.4) | **Reaches us**, the second through `PokerSession`. Pinned by `test_ready_during_a_hand_raises` and `test_ante_takes_the_last_chip_of_a_blind`. |
| `Pluribus::from_str` refuses a damaged line; `next_occupied_seat_after(start, 0)` does not panic (0.28.4) | **Reaches us.** Pinned by one test each. |
| The solver gives no strategy to a hand that holds a board card (0.28.4) | None. `StrategyNode` already left those hands out. |
| Limit, Stud and Razz fixes; bots; player stats; `SolverCache`; checks when a value loads (0.28.4) | None. Not wrapped. |
| `regex` removed (0.28.4) | Four fewer crates in `Cargo.lock`. |
| CI changes only (0.29.1) | None. The library code is the same as in 0.29.0. |
| Breaking changes to `TabularSolver` and `ConvergencePoint` (0.29.0) | None. `tabular` was off before this upgrade. |

**Added here:** `TabularSolver` (chance, public chance and outcome sampling),
`KuhnGame`, `LeducGame` and `ConvergencePoint`. `Cargo.toml` now asks for the
`tabular` feature.

**Available, not wrapped:** `WalkTrace` and `GamePath`, which are for a page that
draws an iteration. Also the older `tabular` solvers: `Cfr`, `ExternalSampling`
and `FictitiousPlay`.

# Record: 0.27.1 → 0.28.1

No compile breaks.

| Upstream change | Effect here |
|---|---|
| 39,395 wrong rows in the heads-up preflop chart (0.28.1) | **Reaches us, silently**, through `Versus.hups_at_deal` and `combined_odds_at_deal`. Pinned by `TestPreflopOdds`. |
| An aborted hand no longer skips a big blind (0.27.2) | **Reaches us, silently**: `advance_button()` after `abort_hand()` can leave the button in place. Pinned by `test_advance_button_after_abort_keeps_the_big_blind`. |
| `Pile` split into `PileAdd`, `PileSwap`, `PileNuts`; `Unsupported::Raises` removed (0.28.0) | None. This wrapper uses none of the moved names. |
| New `BetSizings::max_raises` field (0.28.0) | None. This wrapper uses constructors, and the default of `1` has no raises, as before. |
| `Pile::clean` and `Bard` blank-card fixes (0.28.0, 0.28.1) | None. Not wrapped for the types that changed. |
| `Table::act` antes (0.27.2); `Solver::new_weighted` (0.27.2); bot ranges (0.28.1) | None. Not wrapped. |

**Added here:** `RiverSolver`, and `max_raises` on `BetSizings`.

**Available, not wrapped:** `Solver::compare`, `Solver::score` and weighted
ranges.

# Record: 0.26.0 → 0.27.1

No compile breaks. The changed results come from 0.26.1 and 0.26.2.

| Upstream change | Effect here |
|---|---|
| `Ev` counts a draw as half of the pot (0.26.1) | **Reaches us, silently.** Pinned by `TestEv`. |
| `Versus::combined_odds_at_turn` uses the turn card (0.26.1) | **Reaches us, silently**, and through `RangeEquity`. Pinned by `TestTurnOdds`. |
| `Dealer::start_hand` leaves out players with no chips (0.26.2) | **Reaches us, silently.** Pinned by `test_dealer_leaves_out_a_player_with_no_chips`. |
| `EightOrBetter` lows, `Table::act()` blinds (0.26.1) | None. Not wrapped. |
| Bot fixes (0.26.2, 0.26.3); recorded-hand positions (0.27.1) | None. Bots, stats and hand histories are not wrapped. |
| `games::extensive::ProfileValue` (0.27.0) | None. Not wrapped. |

**Added here:** `StrategyNode`, `EquityRequest`, `bet_sizings`,
`start_hand_with_deck` and the `WinLoseDraw` constructor.

# Record: 0.25.1 → 0.26.0

No compile breaks.

| Upstream change | Effect here |
|---|---|
| `Solver::solve` stops at `target_exploitability` (0.26.0) | **Reaches us, silently.** A default solve can stop long before 10,000 iterations. `SolverConfig` now takes the target and the cap. Pinned by `TestSolverStop`. |
| `Game` refuses a repeated card (0.25.4) | **Reaches us**: `None` or an empty string from four `Game` methods. Pinned by `TestRepeatedCard`. |
| New `SolverConfig` / `BetSizings` fields, `Action::AllIn`, two `SolverError` cases (0.26.0) | None. This wrapper uses constructors and matches none of them. |
| `games::extensive`, Leduc, `tabular` solvers, subgame files (0.26.0) | None. Not wrapped. |

**Found then, fixed in 0.27.0:** `SolverConfig` had no way to take `BetSizings`, so a
Python solve always used half pot and pot. `BetSize`, `BetSizings` and
`ActionFrequencies` were not re-exported.

# Record: 0.11.0 → 0.25.1

Skipped 0.12 to 0.25.0. Done for pkcore EPIC-124a, Phase 4. 234 tests pass.

**Compile breaks (fixed):** pkcore `0.25.0` removed 11 `TableAction` cases
that `kind()` named; their arms are gone. `Pluribus::read_in_log` moved behind
the `persistence` feature in `0.15.0`; `Cargo.toml` now asks for it.

| Upstream change | Effect here |
|---|---|
| Solver: fold pays `pot`, DCFR averaging, honest exploitability (0.16.0); tree capped by effective stack (0.20.7); fixed hand order (0.20.9) | **Reaches us, and the biggest change.** `Solver.iterate()` / `solve()` give different numbers than on 0.11.0, and the same numbers on every run. Pinned by `TestSolverRepeatable`. |
| Every `act_*` refuses an action before the blinds, after the street closes, or out of turn (0.21.0); a refusal writes nothing to the log (0.25.0) | **Reaches us**: `Dealer.bet/call/check/raise_to/all_in/fold` and `PokerSession.apply_action` raise `ValueError` where they used to go through. Pinned by `test_out_of_turn_fold_raises_and_logs_nothing`. |
| `Card::from_str` rejects trailing text (0.16.0) | **Reaches us**: `Card.parse("AsKd")` raises `ValueError`; it used to drop the rest. Pinned by `test_parse_trailing_text_raises`. |
| `Cards::is_dealt` checks for blanks (0.16.0) | **Reaches us**: `Cards.is_dealt` can now be False. Its docstring already said so. |
| `Dealer` no longer re-asks all-in seats (0.12.4); short all-in no longer lowers the bet (0.16.0) | **Reaches us**: hands that used to stall now finish. |
| Button moves by TDA Rule 32 past empty chairs (0.20.2); equal blinds start at UTG (0.21.0) | **Reaches us** at tables with gaps or equal blinds: blind seats and first to act change. |
| `start_hand` refuses during a hand (0.25.0); a failed start refunds every chip (0.25.1); a refused `end_hand` writes nothing (0.25.1) | **Reaches us** through `PokerSession`. |
| `Combo::from_str` no longer prints on a bad token (0.20.5) | **Reaches us**: no stray stdout from `Combo.parse` / `Combos.parse`. |
| New error cases: `NoActionPending`, `BettingNotReopened` (0.21.0), `HandInProgress` (0.25.0) | `ValueError` with new message text. |
| ~25 deprecations (0.16.0); `rand` 0.10, `rusqlite` 0.44 | None. Grepped by name: no use. No `rand`/`rusqlite` type crosses this wrapper. |
| Equity engine, dead cards, `SolverCache`, snapshot version 2, hand histories, bots | None. Not wrapped. |

**Added here:** `PokerSession.advance_button()`, and `kind()` names for
`AllFoldedTo`, `HandAborted`, `StudBringInPost`, `PlayerWins`, `PlayerLoses`,
`PlayerWinsMainPot`, `PlayerWinsSidePot`, `NotEnoughCards`, `TooManyCards`,
`DeckPassesAudit`.

**Found then, fixed in 0.26.0:** `Solver`, `SolverConfig` and `SolverResult` are built
into `pkcore._pkcore` but were not re-exported from `pkcore/__init__.py`, although
their docstrings say `from pkcore import Solver`.

# Record: 0.8.0 → 0.11.0

Skipped the 0.9 and 0.10 lines. **No code changes were needed**; all 228 tests
pass.

| Upstream change | Effect here |
|---|---|
| `store` and `terminal` became **non-default** features | None. `Cargo.toml` already requested `features = ["store"]`, which is what `IndexCardMap`, `SevenFiveBCM` and `HUPResult` need. |
| Combinatorics signatures moved to `impl Iterator` | None. No third-party type was named in this wrapper. |
| `EquityOptions::max_samples` default 100,000 → 25,000 | None — **but this is the silent one.** This wrapper never calls `analysis::equity`, so no exposed method changed its answer. Verified by grep, not by the build. |
| `TableManager` and `TableEvent` deprecated | None. Never wrapped. |
| `Card` deserialization now rejects unparseable indices | None. |

# Available upstream, not wrapped here

- `PokerSession::start_hand_with(rng)` and `run_hand_with` — seeded shuffles.
- `Solver::new_turn` and `new_weighted` — turn spots and weighted ranges.
- `HandHistory` (`hand-histories`) and the bot stack (`bot-profiles`).
- `Table::snapshot` / `Table::restore` and `PokerSession::snapshot` /
  `PokerSession::restore` — postcard byte-identical mid-hand save and resume.
- `Table::showdown` and `Table::audit_chip_total` — the finer tier under
  `end_hand`, letting a UI render the result before the table resets.
- The Pluribus **write** half from 0.10.0 (`Unumable`, `Pluribus::write_log`).

See [table and session](/api/table-session.md).

# Related

- [Version lockstep](/decisions/version-lockstep.md)
- [Build and test](/operations/build-and-test.md)

# Citations

[1] `pkcore` CHANGELOG, versions 0.10.0 to 0.31.0
[2] `CHANGELOG.md` in this repository, `## [0.11.0]` section
