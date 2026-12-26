# 市场维护与验证

[English](maintenance.en.md)

## 检查

使用 Python 3.11+ 和 Git。在市场仓库根目录执行：

```sh
python -B -m unittest discover -s tests -v
python -B scripts/check_releases.py
python -B scripts/update_releases.py
```

第一条离线检查目录格式、校验与更新逻辑、双语文档配对和相对链接。第二条联网读取各固定提交，核对包内两份清单、Skill 入口、运行时版本以及 `v<版本>` 标签指向，不安装插件也不运行包内代码。第三条联网检查各已收录插件是否有更高的正式版 `vX.Y.Z` 标签，默认只读报告；传入 `--apply` 才会把通过校验的新 `source.sha` 写入[市场清单](../.claude-plugin/marketplace.json)。

## 自动更新

已收录插件由[定时工作流](../.github/workflows/update-plugins.yml)每 4 小时（UTC 第 10 分钟）自动运行一次，也可手动触发（默认只读预览，勾选 `publish` 才提交推送 `main`）。决策边界见 [ADR 0002](adr/0002-auto-update-verified-plugin-releases.md)：

- 仅跟踪已收录公开 Git 仓库中严格高于当前版本的正式版 `vX.Y.Z` 标签（忽略预发布，不依赖 GitHub Release）。
- 只检查最高正式版标签；校验失败、标签改指或上游暂不可达时输出告警并保留原固定提交，不回退次新版本，也不影响其他插件继续更新。
- 自动更新只修改 `source.sha`，不会修改来源仓库、包目录或插件名。

## 新增或手工更新插件

1. 确认插件仓库的交付包发生变化；仅改插件包外的 README、测试或开发文档时，不升版本，也不改市场条目。
2. 同步插件清单和 Skill 运行时版本，通过插件仓库自身的检查后发布带 `vX.Y.Z` 标签的提交。GitHub Release 按需创建。
3. 首次收录，或变更来源仓库、包目录、插件名时，修改[市场清单](../.claude-plugin/marketplace.json)和双语 README，运行离线测试与 `scripts/check_releases.py`，按宿主需要试装后提交 PR 审核。已收录插件的常规正式版升级无需再手工提 PR，等待定时同步或本地执行 `python -B scripts/update_releases.py --apply` 即可。
