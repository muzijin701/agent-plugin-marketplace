# 市场维护与验证

[English](maintenance.en.md)

## 检查

使用 Python 3.11+ 和 Git。在市场仓库根目录执行：

```sh
python -B -m unittest discover -s tests -v
python -B scripts/check_releases.py
```

第一条离线检查目录格式、校验逻辑、双语文档配对和相对链接。第二条需要联网，从公开 Git 来源读取各固定提交，检查包内两份清单、Skill 入口及运行时版本，并确认 `v<版本>` 标签对应同一提交。它不安装插件、不运行包内代码，也不更新市场目录。真实试装和业务验收另做。

## 更新插件

1. 确认插件仓库的交付包发生变化；仅改插件包外的 README、测试或开发文档时，不升版本，也不改市场条目。
2. 同步插件清单和 Skill 运行时版本，通过插件仓库的检查后发布带标签的提交。GitHub Release 按需创建。
3. 在[市场清单](../.claude-plugin/marketplace.json)填写公开 Git 地址、包目录和完整发布提交 SHA。运行上述两项检查，按宿主需要试装。提交 PR 时写明改了什么和试装结果，由维护者审核。
