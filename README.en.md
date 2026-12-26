# Agent Plugin Marketplace

[简体中文](README.md)

A public Agent plugin marketplace maintained by [muzijin701](https://github.com/muzijin701). Anyone can open a GitHub pull request to propose a plugin listing or improve the catalog. Plugins are developed and released in their own repositories. The marketplace records installation sources and release commits.

| Plugin | Purpose |
| --- | --- |
| [zen-one-tone-windows](https://github.com/muzijin701/zen-one-tone-windows) | Preview, apply, verify, and roll back unified Windows themes, typography, and non-admin display scaling (Windows 10/11 only). |
| [wx-video-account-notes](https://github.com/muzijin701/wx-video-account-notes) | Turn a WeChat Channels share link into Markdown notes. |
| [tingye-reader](https://github.com/shatianrui/tingye-vibe-app) | Tingye Reader: library, read/listen-split progress, notes and reading stats in the tingye-ios warm-paper design system (Mistral Vibe / Agent Plugins 1.0). |

## Install

Use the GitHub address below to add the public marketplace. To test a local copy with Codex CLI, Claude Code, or Copilot CLI, run the commands from the marketplace repository root and replace the GitHub address with `./`. Replace `<plugin-name>` with a plugin name from the table above.

| Client | Add the marketplace | Install a plugin |
| --- | --- | --- |
| Codex CLI | `codex plugin marketplace add muzijin701/agent-plugin-marketplace` | `codex plugin add <plugin-name>@agent-plugin-marketplace` |
| Claude Code | `claude plugin marketplace add muzijin701/agent-plugin-marketplace` | `claude plugin install <plugin-name>@agent-plugin-marketplace` |
| GitHub Copilot CLI | `copilot plugin marketplace add muzijin701/agent-plugin-marketplace` | `copilot plugin install <plugin-name>@agent-plugin-marketplace` |
| Grok Build | `grok plugin marketplace add muzijin701/agent-plugin-marketplace` | `grok plugin install <plugin-name>` |

Codex desktop can also add this marketplace from the Plugins Directory.

When migrating from a project's original marketplace, install from this marketplace and verify the Skill before disabling the old installation. See the source repositories for standalone Skill installation and direct Antigravity installation.

To update a marketplace install, refresh the marketplace, then update the plugin in the same host and open a new session. For standalone Skill updates, see the source repository.

## Contribute

Open a PR to propose plugins or improve this catalog. Once a plugin is listed, new stable `vX.Y.Z` tags are verified and synced automatically without a manual PR. See [Maintenance and verification](docs/maintenance.en.md) for details.

## License

[MIT License](LICENSE)
