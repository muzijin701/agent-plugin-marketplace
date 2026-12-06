# Marketplace maintenance and verification

[简体中文](maintenance.md)

## Checks

Use Python 3.11+ and Git. Run these commands from the marketplace repository root.

```sh
python -B -m unittest discover -s tests -v
python -B scripts/check_releases.py
```

The first command checks the catalog format, validation logic, bilingual document pairs, and relative links offline. The second requires network access. It reads the pinned commits from their public Git repositories, checks both package manifests, the Skill entry point, and the runtime version, and verifies that the `v<version>` tag points to the same commit. It does not install plugins, run package code, or update the catalog. Test installations and functional acceptance checks are separate.

## Update a plugin

1. Confirm that the deliverable package has changed in the plugin repository. Changes limited to README files, tests, or developer documentation outside the package do not require a version bump or catalog update.
2. Synchronize the plugin manifests and the Skill runtime version. Once the plugin repository's checks pass, publish the tagged commit. Create a GitHub Release if needed.
3. Record the public Git URL, package directory, and full release commit SHA in the [marketplace manifest](../.claude-plugin/marketplace.json). Run both checks above and test installation as needed for each host. In the PR, describe the changes and report the installation results for maintainer review.
