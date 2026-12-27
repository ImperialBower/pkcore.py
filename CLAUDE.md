# pkcore.py project instructions

## Version rule

`pkcore.py`'s major and minor version in `Cargo.toml` must always match the
`pkcore` dependency's. The patch number belongs to this repository and does not
have to match.

- When `pkcore`'s major or minor changes, set `pkcore.py`'s `version` to
  `<major>.<minor>.0` in the same change.
- For anything else that ships (a fix here, a dependency update, a `pkcore`
  patch), bump only this repository's patch number if the current version is
  already released.

## Cross-repository documents

Plans that span repositories are in [`pkdocs`](https://github.com/ImperialBower/pkdocs) (`../pkdocs` when checked out beside this one), not in this repository's own docs.

## Changelog rule

The newest heading in `CHANGELOG.md` must be the version being bumped to — never
`## [Unreleased]`. A version bump writes its heading as
`## [<version>] - <YYYY-MM-DD>` in the same change that edits `Cargo.toml`.

Do not open an empty `## [Unreleased]` section above it. Work that is not yet
bumped belongs under the current version's heading; the next bump renames that
heading. This keeps `make release` runnable at any commit, since it refuses to
tag unless `CHANGELOG.md` already contains `## [<version>]`.
