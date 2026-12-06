# ADR 0001 · Pin tagged plugin release commits in the marketplace

[简体中文](0001-pin-tagged-plugin-releases.md)

Marketplace entries pin verified release commits with version tags instead of following the source repository's default branch. This gives all users the same plugin package and lets maintainers roll back by restoring the previous commit in the entry. Each package update requires a separate marketplace update.

Bump the version and update the marketplace only when the delivered plugin package changes. A GitHub Release is optional. Before updating the marketplace, verify that the version tag points to the pinned commit and that the plugin manifests match the Skill at that commit. The projects recommend standalone Skill installation. The marketplace provides an alternative entry point for host-native plugin installation, and each method serves its own purpose.
