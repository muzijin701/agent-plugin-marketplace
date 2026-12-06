# Agent 协作规则

- 维护市场前阅读[术语](GLOSSARY.md)、[版本固定决策](docs/adr/0001-pin-tagged-plugin-releases.md)和[维护与验证](docs/maintenance.md)。
- 仅在插件包有变化、源码检查通过且对应标签公开后更新市场条目，其余情况保留固定提交。
- 中英文市场 README 维护通用安装命令。插件仓库 README 提供带插件名的原生安装命令，并说明独立 Skill 和 Antigravity 直装方式。
- 同步维护 `.md` 与 `.en.md`，在顶部互链，其余文档链接指向同语言版本。
- 在仓库根目录运行 `python -B -m unittest discover -s tests -v`，离线检查市场目录和双语文档。
- 更新市场条目时，再运行 `python -B scripts/check_releases.py` 联网核验固定提交与版本标签。
- 检查 `git status` 和 `git diff --check`。宿主试装按任务要求执行，推送和发布须经用户授权。
