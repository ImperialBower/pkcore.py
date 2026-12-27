# pkcore.py project instructions

## Version rule

`pkcore.py`'s version in `Cargo.toml` must always match the `pkcore` dependency
version. When `pkcore` is bumped, bump `pkcore.py`'s own `version` field to the
same value in the same change.

## Cross-repository documents

Plans that span repositories are in [`pkdocs`](https://github.com/ImperialBower/pkdocs) (`../pkdocs` when checked out beside this one), not in this repository's own docs.
