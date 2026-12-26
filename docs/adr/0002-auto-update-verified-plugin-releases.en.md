# ADR 0002 · Review initial listings manually and auto-update verified releases

[简体中文](0002-auto-update-verified-plugin-releases.md)

Initial plugin listings, as well as changes to source repositories, package paths, or plugin names, require manual pull-request review. Once listed, a scheduled workflow checks each plugin's pinned public Git repository for newer stable `vX.Y.Z` tags, runs the marketplace release checks without executing upstream code (both manifests, the Skill entry point, the runtime version, and tag-to-commit binding), and pushes verified `source.sha` updates in `.claude-plugin/marketplace.json` directly to `main`.

We chose direct pushes over opening a pull request for every version bump to keep routine catalog maintenance light and consistent with our Scoop and Homebrew sources. The trade-off is that static verification cannot catch every upstream functional defect. The updater therefore fails closed: it skips prereleases, never downgrades, rejects moved same-version tags, does not fall back past a failing highest stable tag, and isolates per-plugin failures so other plugins continue updating.
