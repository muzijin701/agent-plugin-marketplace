# Agent 插件市场

[English](README.en.md)

面向公众的 Agent 插件市场，由 [muzijin701](https://github.com/muzijin701) 维护，欢迎通过 GitHub PR 提议收录插件或改进目录。各插件在原仓库开发和发布，市场登记安装来源与发布提交。

| 插件 | 用途 |
| --- | --- |
| [zen-one-tone-windows](https://github.com/muzijin701/zen-computer-marketplace) | 从一个主色预览、应用、验证和回滚 Windows 主题。 |
| [wx-video-account-notes](https://github.com/muzijin701/wx-video-account-notes) | 将微信视频号分享链接整理成 Markdown 笔记。 |

## 安装

按下表的 GitHub 地址添加公共市场。在 Codex CLI、Claude Code 或 Copilot CLI 里试用本地副本时，从市场仓库根目录运行命令，并把 GitHub 地址替换为 `./`。将 `<plugin-name>` 替换为上表中的插件名。

| 客户端 | 添加市场 | 安装插件 |
| --- | --- | --- |
| Codex CLI | `codex plugin marketplace add muzijin701/agent-plugin-marketplace` | `codex plugin add <plugin-name>@agent-plugin-marketplace` |
| Claude Code | `claude plugin marketplace add muzijin701/agent-plugin-marketplace` | `claude plugin install <plugin-name>@agent-plugin-marketplace` |
| GitHub Copilot CLI | `copilot plugin marketplace add muzijin701/agent-plugin-marketplace` | `copilot plugin install <plugin-name>@agent-plugin-marketplace` |
| Grok Build | `grok plugin marketplace add muzijin701/agent-plugin-marketplace` | `grok plugin install <plugin-name>` |

从项目原有市场迁移时，先安装新市场中的插件并确认 Skill 可用，再停用旧市场中的同名安装。独立 Skill 安装和 Antigravity 直装请参阅各插件仓库。

## 贡献

欢迎提交 PR 新增公开插件、更新发布版本或改进文档。新增或更新条目时，请修改 [市场清单](.claude-plugin/marketplace.json)，提供插件名称、公开 Git 地址、包目录和固定提交 SHA，并在 PR 描述里写明变更内容和试装结果。维护者审核后合并。

在提交前运行目录检查，并用本地市场试装本次变更的插件。

```sh
python -m unittest discover -s tests
```
