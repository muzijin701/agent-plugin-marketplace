# Agent 协作规则

- 维护市场前阅读[术语](GLOSSARY.md)、[版本固定决策](docs/adr/0001-pin-tagged-plugin-releases.md)、[自动更新决策](docs/adr/0002-auto-update-verified-plugin-releases.md)和[维护与验证](docs/maintenance.md)。
- 首次收录或变更来源仓库、包目录、插件名须经人工 PR 审核；已收录插件由定时工作流（`.github/workflows/update-plugins.yml`）按公开正式版 `vX.Y.Z` 标签自动校验并更新 `source.sha`，不执行上游代码。
- 中英文市场 README 维护通用安装命令。插件仓库 README 提供带插件名的原生安装命令，并说明独立 Skill 和 Antigravity 直装方式。
- GitHub Actions 工作流引用外部 Action 时固定为 40 位完整提交 SHA，并在行尾注明 `# vX` 版本注释。
- 同步维护 `.md` 与 `.en.md`，在顶部互链，其余文档链接指向同语言版本。
- 在仓库根目录运行 `python -B -m unittest discover -s tests -v`，离线检查市场目录、更新器逻辑和双语文档。
- 更新或核验市场条目时，运行 `python -B scripts/check_releases.py` 联网核验固定提交与版本标签；`python -B scripts/update_releases.py` 默认只读报告，加 `--apply` 写入已验证更新。
- 检查 `git status` 和 `git diff --check`。宿主试装按任务要求执行，推送和发布须经用户授权。
