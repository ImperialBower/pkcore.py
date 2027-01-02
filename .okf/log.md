# Update Log

## 2027-01-01
* **Update**: Recorded the `pkcore` 0.29.1 → 0.31.0 upgrade in [pkcore upgrades](/decisions/pkcore-upgrades.md). Nothing in it reaches this package.
* **Update**: Recorded the `pkcore` 0.28.1 → 0.29.1 upgrade and its silent-change audit in [pkcore upgrades](/decisions/pkcore-upgrades.md). Added `TabularSolver` and its games to [GTO and solving](/api/gto.md), and `src/tabular.rs` to [the module map](/architecture/module-map.md).

## 2026-12-31
* **Update**: Recorded the `pkcore` 0.27.1 → 0.28.1 upgrade and its silent-change audit in [pkcore upgrades](/decisions/pkcore-upgrades.md). Added `RiverSolver` and `max_raises` to [GTO and solving](/api/gto.md).

## 2026-12-27
* **Update**: `Cargo.lock` is now committed and builds use `--locked`. Recorded in [version lockstep](/decisions/version-lockstep.md), [pkcore upgrades](/decisions/pkcore-upgrades.md) and [release](/operations/release.md).
* **Update**: Loosened [version lockstep](/decisions/version-lockstep.md) from the full version to major.minor, so this package owns its patch number. Updated [project](/project.md) and [the changelog rule](/decisions/changelog-heading.md) to match.
* **Update**: Recorded the `pkcore` 0.26.0 → 0.27.1 upgrade in [pkcore upgrades](/decisions/pkcore-upgrades.md). Added `StrategyNode`, `bet_sizings` and `EquityRequest` to [GTO and solving](/api/gto.md), `start_hand_with_deck` to [table and session](/api/table-session.md), and two files to [the module map](/architecture/module-map.md).

## 2026-12-24
* **Update**: Recorded the `pkcore` 0.25.1 → 0.26.0 upgrade in [pkcore upgrades](/decisions/pkcore-upgrades.md). Added the two stop settings to [the solver](/api/gto.md).

## 2026-12-20
* **Update**: Recorded the `pkcore` 0.11.0 → 0.25.1 upgrade and its silent-change audit in [pkcore upgrades](/decisions/pkcore-upgrades.md). Noted `PokerSession.advance_button()` and the full `TableAction.kind()` names in [table and session](/api/table-session.md).

## 2026-08-30
* **Creation**: Added [the changelog heading rule](/decisions/changelog-heading.md) — the newest `CHANGELOG.md` heading is the version being bumped to, never `[Unreleased]`. Updated [release](/operations/release.md), [version lockstep](/decisions/version-lockstep.md) and [pkcore upgrades](/decisions/pkcore-upgrades.md) to match.
* **Creation**: Established the bundle with `okf_init.py` and replaced the scaffold with real content — [project](/project.md), [architecture](/architecture/index.md), [API surface](/api/index.md), [operations](/operations/index.md) and [decisions](/decisions/index.md).
* **Update**: Recorded the `pkcore` 0.8.0 → 0.11.0 upgrade and its silent-change audit in [pkcore upgrades](/decisions/pkcore-upgrades.md).
