---
type: Decision
title: Major.minor lockstep with pkcore
description: pkcore.py's major and minor version match the pkcore version it wraps; the patch number is its own.
tags: [versioning, policy, semver]
timestamp: 2026-12-27T00:00:00Z
---

# The rule

> `pkcore.py`'s major and minor version in `Cargo.toml` must always match the
> `pkcore` dependency's. The patch number belongs to this repository and does not
> have to match.
>
> - When `pkcore`'s major or minor changes, set `pkcore.py`'s `version` to
>   `<major>.<minor>.0` in the same change.
> - For anything else that ships (a fix here, a dependency update, a `pkcore`
>   patch), bump only this repository's patch number if the current version is
>   already released.

This is recorded in the repository's `CLAUDE.md`.

# Why

The package is a **pure binding layer** — it adds no poker behaviour of its own
([binding layer](/architecture/binding-layer.md)). Matching major.minor lets the
version string alone say which `pkcore` line it wraps: `0.27.x` here is `pkcore`
`0.27.x`.

Until 0.26.0 the whole version had to match, patch included. That broke down on
2026-12-27: two security advisories against `pyo3` needed a fix here, 0.26.0 was
already on PyPI, and the rule gave no free number without a `pkcore` bump.

The full match also promised more than it delivered. The requirement
`pkcore = "0.27.1"` accepts any later `0.27.x`, and `Cargo.lock` was not
committed then, so a build took the newest `pkcore` patch whatever this package's
version said.

# Consequences

- **Patch numbers do not correspond.** `pkcore.py` 0.27.0 wraps `pkcore`
  0.27.1 or later.
- **`Cargo.lock` is committed, and it is the record of which `pkcore` a release
  has.** CI and the wheel builds use `--locked`, so they fail if it is out of
  date. A new `pkcore` patch comes in only with `cargo update -p pkcore`.
- **A breaking change made only here has no minor number of its own.** It waits
  for the next `pkcore` minor.
- Minor versions here are **not contiguous**. This repo has jumped 0.2.1 → 0.7.0
  and 0.9.0 → 0.11.0, because it follows upstream.
- `pyproject.toml` uses `dynamic = ["version"]`, so maturin reads the version
  out of `Cargo.toml`. There is exactly one place to edit.
- A bump touches `Cargo.toml` `[package] version`, `Cargo.lock` (via a build), the `pkcore` dependency if
  that is what changed, and `CHANGELOG.md`'s newest heading — see
  [the changelog rule](/decisions/changelog-heading.md).

# How to bump

```bash
# 1. edit the version in Cargo.toml (and the pkcore dependency, if it changed)
# 2. rebuild, which also updates Cargo.lock, and check the API
make build && make test
# 3. write the CHANGELOG heading as ## [<version>] - <YYYY-MM-DD>
```

See [pkcore upgrades](/decisions/pkcore-upgrades.md) for what to check when
`pkcore` changes, and [release](/operations/release.md) for shipping it.
