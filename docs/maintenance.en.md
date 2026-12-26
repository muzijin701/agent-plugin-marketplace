# Marketplace maintenance and verification

[简体中文](maintenance.md)

## Checks

Use Python 3.11+ and Git. Run these commands from the marketplace repository root.

```sh
python -B -m unittest discover -s tests -v
python -B scripts/check_releases.py
python -B scripts/update_releases.py
```

The first command checks the catalog format, validation and updater logic, bilingual document pairs, and relative links offline. The second requires network access: it reads the pinned commits from their public Git repositories, checks both package manifests, the Skill entry point, and the runtime version, and verifies that the `v<version>` tag points to the same commit without installing plugins or running package code. The third checks listed plugins for newer stable `vX.Y.Z` tags in read-only mode; pass `--apply` to write verified `source.sha` updates to the [marketplace manifest](../.claude-plugin/marketplace.json).

## Automatic updates

The [scheduled update workflow](../.github/workflows/update-plugins.yml) runs every four hours (at 10 minutes past the hour, UTC) and also supports manual runs (read-only by default unless `publish` is checked). See [ADR 0002](adr/0002-auto-update-verified-plugin-releases.en.md) for the trust boundary:

- Tracks only stable `vX.Y.Z` Git tags strictly newer than the currently pinned version (prereleases are skipped; GitHub Releases are optional).
- Evaluates only the highest stable tag; if validation fails, a same-version tag moved, or the upstream is unreachable, the entry is skipped with a warning and other plugins still proceed.
- Updates only `source.sha`, never changing the source repository URL, package path, or plugin name.

## Add or manually update a plugin

1. Confirm that the deliverable package has changed in the plugin repository. Changes limited to README files, tests, or developer documentation outside the package do not require a version bump or catalog update.
2. Synchronize the plugin manifests and the Skill runtime version. Once the plugin repository's own checks pass, publish the `vX.Y.Z` tagged commit. Create a GitHub Release if needed.
3. For initial listings—or changes to the source URL, package path, or plugin name—update the [marketplace manifest](../.claude-plugin/marketplace.json) and both READMEs, run the offline tests and `scripts/check_releases.py`, test installation as needed for each host, and open a PR for maintainer review. Routine stable releases of already-listed plugins do not require manual PRs; wait for the scheduled sync or run `python -B scripts/update_releases.py --apply` locally.
