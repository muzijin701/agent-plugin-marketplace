# Agent Plugin Marketplace

[简体中文](README.md)

A public Agent plugin marketplace maintained by [muzijin701](https://github.com/muzijin701). Anyone can open a GitHub pull request to propose a plugin listing or improve the catalog. Plugins are developed and released in their own repositories. The marketplace records installation sources and release commits.

| Plugin | Purpose |
| --- | --- |
| [zen-one-tone-windows](https://github.com/muzijin701/zen-computer-marketplace) | Preview, apply, verify, and roll back coordinated Windows themes from one seed color. |
| [wx-video-account-notes](https://github.com/muzijin701/wx-video-account-notes) | Turn a WeChat Channels share link into Markdown notes. |

## Install

Use the GitHub address below to add the public marketplace. To test a local copy with Codex CLI, Claude Code, or Copilot CLI, run the commands from the marketplace repository root and replace the GitHub address with `./`. Replace `<plugin-name>` with a plugin name from the table above.

| Client | Add the marketplace | Install a plugin |
| --- | --- | --- |
| Codex CLI | `codex plugin marketplace add muzijin701/agent-plugin-marketplace` | `codex plugin add <plugin-name>@agent-plugin-marketplace` |
| Claude Code | `claude plugin marketplace add muzijin701/agent-plugin-marketplace` | `claude plugin install <plugin-name>@agent-plugin-marketplace` |
| GitHub Copilot CLI | `copilot plugin marketplace add muzijin701/agent-plugin-marketplace` | `copilot plugin install <plugin-name>@agent-plugin-marketplace` |
| Grok Build | `grok plugin marketplace add muzijin701/agent-plugin-marketplace` | `grok plugin install <plugin-name>` |

When migrating from a project's original marketplace, install from this marketplace and verify the Skill before disabling the old installation. See the source repositories for standalone Skill installation and direct Antigravity installation.

## Contribute

Open a pull request to propose a public plugin, update a release, or improve the documentation. For new or updated entries, edit the [marketplace manifest](.claude-plugin/marketplace.json) with the plugin name, public Git URL, package directory, and pinned commit SHA. Describe the change and include the results of a test installation in the pull request. Maintainers review contributions before merging.

Run the catalog check and test-install affected plugins from a local copy of the marketplace.

```sh
python -m unittest discover -s tests
```
