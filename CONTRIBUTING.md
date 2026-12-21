# 贡献指南

感谢参与免费午餐学校微博公示核查技能包！欢迎补充识别案例、完善规则说明、修复脚本或改进文档。

## 报告问题

- 规则 / 文案问题：请使用 Bug Report 模板，说明涉及哪份 `references/` 或 `SKILL.md`、具体条目与依据。
- 脚本问题：请说明 Python 版本、是否安装 Pillow / Playwright、完整报错与最小复现配置。
- 安全或隐私问题：不要公开提交 Issue，按 [SECURITY.md](SECURITY.md) 私下联系；**请勿上传真实学校的隐私照片、票据或账号信息**。

## 修改规则的两条硬约束

1. 标准版（`free-lunch-weibo-audit/`）与提速版（`free-lunch-weibo-audit-fast/`）的核查口径与铁律必须完全一致。共享的 5 份 references 与 4 个脚本必须保持逐字节一致，CI 会检查。
2. 不得删减或弱化「全量采集不过滤」「历史版本不覆盖」「先算后读」「结论与拼图同批交付」等铁律；如确需调整，请附《处理办法》原文依据并同时更新两版。

## 提交 PR

```bash
python -m pip install -r requirements-dev.txt
python -m compileall -q free-lunch-weibo-audit free-lunch-weibo-audit-fast
python -m unittest discover -s tests -v
```

- 修改共享脚本时，请同步复制到 `free-lunch-weibo-audit-fast/scripts/`。
- 新示例只能使用合成数据或已公开且可再分发的材料，并在示例中明确标注。
- 同步更新受影响的 `README.md`、`README.zh-CN.md`、`SKILL.md` 或 `references/` 文档。

## 许可

提交贡献即表示同意按 [MIT License](LICENSE) 授权你的贡献。