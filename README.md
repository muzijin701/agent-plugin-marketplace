# Agent 插件市场

[English](README.en.md)

面向公众的 Agent 插件市场，由 [muzijin701](https://github.com/muzijin701) 维护，欢迎通过 GitHub PR 提议收录插件或改进目录。各插件在原仓库开发和发布，市场登记安装来源与发布提交。

| 插件 | 用途 |
| --- | --- |
| [zen-one-tone-windows](https://github.com/muzijin701/zen-one-tone-windows) | 预览、应用、验证和回滚统一的 Windows 主题配色、字体字号与免管理员显示缩放（仅支持 Windows 10/11）。 |
| [wx-video-account-notes](https://github.com/muzijin701/wx-video-account-notes) | 将微信视频号分享链接整理成 Markdown 笔记。 |
| [tingye-reader](https://github.com/shatianrui/tingye-vibe-app) | 听页·阅读知识库：书库、读听分离进度、摘记与阅读统计，暖纸设计系统（Mistral Vibe / Agent Plugins 1.0）。 |

## 安装

按下表的 GitHub 地址添加公共市场。在 Codex CLI、Claude Code 或 Copilot CLI 里试用本地副本时，从市场仓库根目录运行命令，并把 GitHub 地址替换为 `./`。将 `<plugin-name>` 替换为上表中的插件名。

| 客户端 | 添加市场 | 安装插件 |
| --- | --- | --- |
| Codex CLI | `codex plugin marketplace add muzijin701/agent-plugin-marketplace` | `codex plugin add <plugin-name>@agent-plugin-marketplace` |
| Claude Code | `claude plugin marketplace add muzijin701/agent-plugin-marketplace` | `claude plugin install <plugin-name>@agent-plugin-marketplace` |
| GitHub Copilot CLI | `copilot plugin marketplace add muzijin701/agent-plugin-marketplace` | `copilot plugin install <plugin-name>@agent-plugin-marketplace` |
| Grok Build | `grok plugin marketplace add muzijin701/agent-plugin-marketplace` | `grok plugin install <plugin-name>` |

Codex 桌面端也可在插件目录中添加该市场。

从项目原有市场迁移时，先安装新市场中的插件并确认 Skill 可用，再停用旧市场中的同名安装。独立 Skill 安装和 Antigravity 直装请参阅各插件仓库。

更新市场版时，先在同一个宿主刷新市场，再用它的插件更新入口，完成后开启新会话。独立 Skill 的更新命令见对应项目。

## 贡献

欢迎通过 PR 新增公开插件或改进目录。已收录插件发布新的正式版 `vX.Y.Z` 标签后，市场会定时自动校验并同步固定提交，常规升级无需再提 PR；详见[维护与验证](docs/maintenance.md)。

## 许可证

[MIT 许可证](LICENSE)
