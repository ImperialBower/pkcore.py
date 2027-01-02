# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project tracks [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
The major and minor version match the underlying `pkcore` dependency; the patch
version is this package's own.

## [0.31.0] - 2027-01-01

### Changed

- **Upgraded `pkcore` from `0.29.1` to `0.31.0`.** No results change. This package
  does not use the code that `pkcore` fixed or added.

## [0.29.0] - 2027-01-01

### Added

- **`TabularSolver`, three sampling solvers for toy games.** They are for learning
  how solvers work, not for hold'em. Make one with `chance_sampling()`,
  `public_chance_sampling()` or `outcome_sampling()`, for a `KuhnGame` or a
  `LeducGame`. It gives the strategy and how far it is from perfect play.
- **`TabularSolver.at_states()` and `at_public_states()` compare solvers at equal
  work.** They and `at_iterations()` return `ConvergencePoint` objects.

### Changed

- **Upgraded `pkcore` from `0.28.1` to `0.29.1`.** Some results change; see below.
- **`Combos.parse()` raises `ValueError` for a dash range whose ends do not
  match,** such as `AKs-QJo`. Before, it gave an empty range.
- **`Dealer.ready()` raises `ValueError` during a hand.** Before, a player who had
  folded could come back into the hand.
- **`Pluribus.parse()` raises `ValueError` for a damaged line.** Before, it could
  give an event with blank cards.

### Fixed

- **Ranges give the right hands.** `42`, `43+`, `K2s+` and dash ranges such as
  `K9s-K6s` gave no hands. `32+` gave only `32`, and is now all connectors. `QJ+`
  gave A-J in place of A-K.
- **`EquityRequest` gives the right estimate with two or more ranges,** or with an
  unknown hand before a range. `AA,QQ` against `AA` tied 48% of the time, and now
  ties 14%. Work out saved estimates again.
- **`PokerSession.start_hand()` works when the ante takes the last chip of a
  blind.** That player is all-in. Before, it raised `ValueError`.
- **`TableNoCell.next_occupied_seat_after(start, 0)` gives `start`.** Before, it
  could panic.

## [0.28.0] - 2026-12-31

### Added

- **`RiverSolver`, a much faster solver for the river.** It takes the same
  `SolverConfig` as `Solver` and returns the same `SolverResult`. On four spots,
  solved to 0.5% of the pot, it was about 130 to 9,500 times faster. Wide ranges
  gain the most. `Solver` is unchanged.
- **The solvers can have raises.** `BetSizings.uniform()` and `BetSizings.new()`
  take `max_raises`, the most bets and raises on one street. The first bet counts
  as one, so the default of `1` has no raises, as before.

### Changed

- **Upgraded `pkcore` from `0.27.1` to `0.28.1`.** Some results change; see below.

### Fixed

- **`Versus.hups_at_deal()` gives the right preflop odds.** 39,395 of the 812,175
  rows in `pkcore`'s heads-up chart were wrong: A♠ 9♠ against A♥ 5♠ won 28% of
  the time, and is now 61%. `Versus.combined_odds_at_deal()` adds these rows up,
  so odds against a range can change too. Work out saved preflop odds again.
- **`PokerSession.abort_hand()` no longer makes a player skip the big blind.** The
  player who got the big blind back still owes it, so the next
  `advance_button()` can leave the button where it is.

## [0.27.0] - 2026-12-27

### Security

- **Upgraded `pyo3` from `0.28` to `0.29`.** This fixes an out-of-bounds read in
  the `PyList` and `PyTuple` iterators (GHSA-36hh-v3qg-5jq4) and a missing `Sync`
  bound on `PyCFunction::new_closure` (GHSA-chgr-c6px-7xpp).

### Added

- **`SolverResult.root()` gives the strategy.** It returns a `StrategyNode`: who
  acts, the pot, the actions, and how often each hand takes each action. Follow
  `child(index)` to the next decision. Before, a solve only said how close to
  perfect play it was.
- **`SolverConfig` takes `bet_sizings`,** by keyword. Before, a `BetSizings` had
  no effect and every solve used half pot and pot. `BetSizings.uniform()` and
  `BetSizings.new()` also take `all_in=True`.
- **`EquityRequest` works out equity for 2 to 10 players.** Each player is a
  hand, a range or unknown. It takes a board, dead cards and a seed, and returns
  an `EquityReport` with one `PlayerEquity` per player.
- **`PokerSession.start_hand_with_deck()`** deals from a deck in the order given,
  so a hand can be repeated.
- **`WinLoseDraw(wins, losses, draws=0)`.** The docs of `Ev` already used it, but
  it did not exist.

### Changed

- **Upgraded `pkcore` from `0.26.0` to `0.27.1`.** These results change:
  - `Ev` counts a draw as half of the pot. Before, it counted as zero.
  - `Versus.combined_odds_at_turn()`, and `RangeEquity` on a turn board, use the
    turn card. Before, they returned flop odds.
  - `Dealer.start_hand()` leaves out players with no chips. Before, they got
    cards and could owe a blind.
- **The patch version is now this package's own.** The major and minor numbers
  still match `pkcore`, so `0.27.x` wraps `pkcore` `0.27.x`. The patch numbers no
  longer have to match, so a fix here does not need a `pkcore` release.

- **Releases are built from a committed `Cargo.lock`.** Before, each build took
  the newest `pkcore` patch, so results could change with no entry here.

### Fixed

- **Ten classes can be imported from `pkcore`:** `ActionFrequencies`, `BetSize`,
  `BetSizings`, `DealEval`, `Ev`, `Percentage`, `PotOdds`, `RangeEquity`, `Ranks`
  and `RiverEval`. Their docs already said so, but only `pkcore._pkcore` had
  them. A test now checks that every class is exported.

## [0.26.0] - 2026-12-24

### Changed

- **Upgraded `pkcore` from `0.25.1` to `0.26.0`.**
- **`Solver.solve()` can stop early.** It now stops when exploitability is 0.1
  chips per hand or less. Before, it always ran 10,000 iterations. To get the
  old behaviour, pass `target_exploitability=0.0` to `SolverConfig`.
- **A repeated card is refused.** If a card is in a hand and on the board,
  `Game.flop_eval()` and `Game.turn_eval()` return `None`, and
  `Game.turn_nuts_display()` and `Game.river_display()` return an empty string.
  Before, they gave odds for a deal that cannot happen.

### Added

- **`SolverConfig` takes `max_iterations` and `target_exploitability`**, by
  keyword, and has a getter for each. A target that is negative or not finite
  raises `ValueError`.
- **`Solver`, `SolverConfig` and `SolverResult` can be imported from `pkcore`.**
  Their docs already said so, but only `pkcore._pkcore` had them.

### Fixed

- The docs of `SolverResult.exploitability` gave the wrong unit. It is chips per
  hand, not milli-big-blinds.
- The docs of `Solver.iterate()` said that it returns the exploitability. It
  returns the first player's average result, in chips.

## [0.25.1] - 2026-12-20

### Changed

- **Upgraded `pkcore` from `0.11.0` to `0.25.1`** (pkcore EPIC-124a, Phase 4).
  The `pkcore` dependency now also turns on the `persistence` feature, which
  `Pluribus.read_log` needs since pkcore `0.15`.
- **`TableAction.kind()` names every event pkcore logs.** pkcore `0.25.0`
  removed 11 cases that it never logged (`Pause`, `SetButton`, `ForcedBets`,
  `ForcedBet`, `ForceDealt`, `SplitPots`, `MainPot`, `SidePot`, `SplitPot`,
  `TakeBoardCards`, `ClosesTheAction`), so `kind()` no longer returns those
  names. These events used to come back as `"Other"` and now have their own
  names: `AllFoldedTo`, `HandAborted`, `StudBringInPost`, `PlayerWins`,
  `PlayerLoses`, `PlayerWinsMainPot`, `PlayerWinsSidePot`, `NotEnoughCards`,
  `TooManyCards`, `DeckPassesAudit`.
- **Behaviour from pkcore that Python callers now see:**
  `PokerSession.start_hand()` raises `ValueError` while a hand is in
  progress (call `end_hand()` or `abort_hand()` first). A failed start hands
  back every chip. A session's log now also records the shuffle, the new
  hand and a fold-win.

### Added

- **`PokerSession.advance_button()`.** Moves the button to the next seat
  between hands. Before this, the button never moved in a Python session.
  Raises `ValueError` during a hand.

## [0.11.0] - 2026-08-30

### Breaking (package rename)

- Renamed the project from `pkpy` to `pkcore.py`. The PyPI distribution is now
  `pkcore.py` (was `pkpython`) and the Python import is `pkcore` (was `pkpy`):

  ```bash
  pip install pkcore.py
  ```

  ```python
  from pkcore import Card   # was: from pkpy import Card
  ```

  The Rust crate is `pkcore-py` (Cargo names cannot contain a dot; the crate is
  not published to crates.io). The compiled extension module is
  `pkcore._pkcore` (was `pkpy._pkpy`). The repository moved to
  `ImperialBower/pkcore.py`; the old GitHub URL redirects. `pkpython` on PyPI
  receives no further releases.

### Changed

- Bumped the `pkcore` dependency from `0.8.0` to `0.11.0`, skipping the `0.9`
  and `0.10` lines. No code changes were needed; the crate compiles cleanly and
  all 228 tests pass against the new version.
- Bumped the `pkcore-py` crate version to `0.11.0` to stay in lockstep with
  `pkcore`.

  Three upstream changes were checked against these bindings and none of them
  reach the Python API:

  - `pkcore` 0.11.0 made `store` and `terminal` non-default features.
    `Cargo.toml` here already requested `features = ["store"]`, so the storage
    types (`IndexCardMap`, `SevenFiveBCM`, `HUPResult`) are unaffected.
  - `pkcore` 0.11.0 lowered the `EquityOptions::max_samples` default from
    100,000 to 25,000 — a silent precision change. These bindings never call
    `analysis::equity`, so no exposed method changes its answer.
  - `pkcore` 0.11.0 deprecated `TableManager` and `TableEvent`. Neither was
    ever wrapped here.

  Upstream additions not yet exposed in Python: `Table::snapshot` /
  `Table::restore` and `PokerSession::snapshot` / `PokerSession::restore`
  (postcard byte-identical save/resume), the finer `Table::showdown` and
  `Table::audit_chip_total` tier under `end_hand`, and the Pluribus
  `Unumable` export half added in `pkcore` 0.10.0.

- Relicensed from `GPL-3.0-or-later` to `MIT OR Apache-2.0`, matching `pkcore`.
  Replaced `LICENSE` with `LICENSE-MIT` and `LICENSE-APACHE`; updated
  `Cargo.toml`, `pyproject.toml` classifiers, and the README badges.

## [0.7.0] - 2026-08-22

### Changed

- Bumped `pkcore` dependency from `0.2.1` to `0.7.0`, skipping the `0.3`, `0.4`,
  `0.5` and `0.6` lines.
- Bumped `pkpy` crate version to `0.7.0` to stay in lockstep with `pkcore`.

### Breaking (Python API)

- **`Deck.get(index)` returns `Card | None` instead of `Card`.** `pkcore` 0.7.0
  made `Deck::get` return `Option<Card>` rather than indexing out of bounds, so
  an index outside `0..=51` is now `None` in Python instead of an abort. Callers
  that trusted the index are unaffected; callers that pass computed indices
  should check for `None`.
- **`PokerSession.next_actor()` raises instead of returning `None` on a failed
  street advance.** `pkcore` 0.7.0 changed `next_actor` to
  `Result<Option<u8>, PKError>` (`DEFECT_019`). Previously a dry deck collapsed
  to `None`, which every `while (actor := session.next_actor()) is not None`
  loop reads as "hand over" — `end_hand()` then raised `ActionIsntFinished` and
  the pot was stranded. Only "no streets remain" is still `None`; a real failure
  now raises `ValueError`. Recover with `abort_hand()`.
- **`KuhnCfr.train(iterations)` can raise.** `pkcore` 0.7.0 changed
  `KuhnCfr::train` to return `Result<(), PKError>`. pkpy previously discarded
  that result, so a training error produced a silently half-trained strategy.
- **`SevenFiveBCM.from_cards` and `IndexCardMap.from_cards` raise `ValueError` on
  an unsupported card count.** `pkcore` 0.6.0 replaced `Ok(Self::default())` with
  `Err(PKError::InvalidCardCount)`. Code that relied on a rank-0 default for a
  three-card input must catch the error instead.

### Added

- **`PokerSession.abort_hand()` → `int`.** Abandons a hand that cannot continue,
  returning each player's committed chips and resetting the table. This is the
  documented escape hatch for a `Failed` step and for a raising `next_actor()`;
  `end_hand()` cannot settle such a hand because there was no showdown.
- **`SessionStep` gained the `"Failed"` kind and a `SessionStep.error()`
  accessor.** `pkcore` 0.7.0 added `SessionStep::Failed(PKError)` for a hand that
  cannot continue (dealing or chip collection failed mid-hand). `kind()` now
  returns `"Failed"` for it and `error()` returns the message as a `str`; it
  returns `None` for every other kind.

### Migration notes

Drive-a-hand loops should handle the new failure kind:

```python
session.start_hand()
while True:
    step = session.next_step()
    if step.kind() == "Failed":
        session.abort_hand()       # NOT end_hand() — no showdown to resolve
        break
    if step.kind() == "HandComplete":
        session.end_hand()
        break
    if step.kind() == "PlayerToAct":
        session.apply_action(step.seat(), decide(step.seat()))
```

Verified with `make ayce`: 228 pytest tests pass, `demo.py` and all three
examples (`the_hand.py`, `calc.py`, `gto.py`) run clean.

---

## [0.2.1] - 2026-07-10

### Changed

- Bumped `pkcore` dependency from `0.2.0` to `0.2.1`.
- Bumped `pkpy` crate version to `0.2.1` to stay in lockstep with `pkcore`.

### Security (inherited from `pkcore` 0.2.1)

`pkcore` 0.2.1 is a dependency-hygiene patch with **no public API, behavior, or
wire-format changes** — the postcard binary encoding is byte-identical, so solver
caches and hand-history data are unaffected. It carries two supply-chain fixes that
flow through to pkpy's dependency tree:

- **`crossbeam-epoch` 0.9.18 → 0.9.20 (RUSTSEC-2026-0204).** Fixes an invalid pointer
  dereference in `crossbeam-epoch`'s `fmt::Pointer`/`Display` impl. Pulled in
  transitively via `rayon`; a lockfile-only change.
- **`atomic-polyfill` (RUSTSEC-2023-0089) removed from the tree.** `pkcore` now builds
  `postcard` with `default-features = false`, dropping the default `heapless-cas`
  feature that pulled the unmaintained `atomic-polyfill` crate. It is gone from
  pkpy's dependency graph after this bump.

### Migration notes

- Public Rust API of `pkcore` is **unchanged**. No method signatures, types, or
  imports moved. pkpy compiles clean against `pkcore 0.2.1` with no source changes
  (verified via `cargo check` against local `pkcore 0.2.1`).
- No Python-facing behavior changes: the same bindings, method names, and return
  values as under `pkcore 0.2.0`.

---

## [0.2.0] - 2026-07-08

> **Never published to PyPI.** This version was tagged in-tree but not released; its
> changes reach users for the first time bundled into 0.2.1. It is the first pkpy build
> on the `pkcore` 0.2.x line — pkpy migrated **directly from `pkcore` 0.0.54**, skipping
> the 0.1.x series.

### Changed

- Bumped `pkcore` dependency from `0.0.54` to `0.2.0`, and enabled pkcore's **`store`
  feature** explicitly. `pkcore` 0.2.0 moved storage/BCM and solver persistence behind
  cargo features (previously always compiled in); pkpy now opts into `store` so BCM
  loading and `SolverResult` save/load continue to work.
- Bumped `pkpy` crate version to `0.2.0` to stay in lockstep with `pkcore`.
- **Internal migration to pkcore 0.2.0's reorganized module tree** (the `casino` package
  reorg and the `TableNoCell → Table` type rename). Import paths in the Rust binding layer
  were updated (`casino::table::event` → `casino::action` / `casino::table_celled::event`,
  `casino::table::seats::*` → `casino::equity::*`, `casino::table::winnings` →
  `casino::winnings`, `casino::table_no_cell::TableNoCell` → `casino::table::Table`, etc.).

  **No Python-facing class or method names changed.** pkpy deliberately preserves its
  existing Python names — `TableNoCell`, `PlayerNoCell`, `SeatNoCell`, `SeatsNoCell`,
  `TableAction`, `TableLog`, `SeatEquity`, `Seatbit`, `Winnings`, `PotWin`, and the rest —
  so existing Python code imports and calls exactly the same symbols. The pkcore rename is
  invisible from Python.

### Behavior change (inherited from `pkcore` 0.2.0)

- **`DealEval(hole_cards)` is now fallible.** The constructor previously always succeeded;
  it now raises a Python exception when the hole cards are invalid. This follows pkcore
  0.2.0 changing `DealEval::new` to return a `Result` as part of the panic-boundary /
  error de-leak audit work. Wrap `DealEval(...)` in `try/except` if you pass unvalidated
  input; the happy path is unchanged.
- Errors surfaced from the dealer/eval paths are now pkcore's own error enums (the 0.2.0
  "no format-crate leak" change). pkpy still maps them to Python exceptions via the same
  `to_py_err` path, so raised exception messages may differ slightly from 0.0.54.

### Migration notes

- **No Python source changes required** for typical usage: same class names, same methods,
  same imports.
- The one behavioral gotcha is `DealEval(...)` now raising on invalid hole cards instead of
  being infallible.
- Card `Display` / `FromStr` string forms (e.g. `"6♠ 6♥"`) and serialized representations
  are unchanged, so data produced under 0.0.54 remains readable.

---

## [0.0.54] - 2026-04-30

### Changed

- Bumped `pkcore` dependency from `0.0.53` to `0.0.54`.
- Bumped `pkpy` crate version to `0.0.54` to stay in lockstep with `pkcore`.

### Fixed (inherited from `pkcore` 0.0.54)

No pkpy code was modified for this release, but the upstream fix changes
observable behavior on one Python-exposed method, `TableNoCell.to_call()`.

- **Short-stacked big blind — call target now anchored to the configured BB.**
  When the BB is all-in for less than the configured big blind (e.g. BB=100
  but stack=30), `TableNoCell.to_call()` now returns the full configured BB
  (`100`) instead of the amount the BB physically posted (`30`). Other
  players must call the full configured amount; chip conservation is
  preserved at showdown via side-pot stratification (multiway) or
  uncalled-bet returns (heads-up / no second contestant at that tier).
  This matches standard cardroom rules (TDA, WSOP).
- **`act_call` now degrades gracefully when the caller is short.** When a
  caller cannot cover the call target, the action is converted to an
  all-in for the caller's remaining stack rather than erroring on
  insufficient chips. Surfaced through pkpy via `PokerSession.apply_action`.
- **`min_raise` stays anchored to the configured BB** even when the BB is
  all-in for less. Prior behavior could allow under-sized raises in the
  short-BB scenario.

### Migration notes

- Public Rust API of `pkcore` is **unchanged**. No method signatures, types,
  or imports moved. pkpy compiles clean against `pkcore 0.0.54` with no
  source changes.
- If you have Python code that asserts specific chip math against a
  short-stacked-BB scenario built on pkcore 0.0.53 semantics, those
  assertions will need to be updated. The pkpy test suite does not
  currently exercise this scenario, so the in-tree tests remain green.

---

Earlier releases pre-date this changelog. See `git log` for prior history.
