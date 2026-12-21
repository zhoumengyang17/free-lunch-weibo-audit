# 示例

本目录提供不含任何真实学校 / 个人数据的合成示例：

- `evidence_sheet_demo.json` + `demo-receipt.png`：单点证据拼图（版式 A）的最小可运行配置，输出 `docs/assets/evidence-sheet-demo.png`。
- `make_demo.sh`：在任意目录重新生成示例图（需安装 Pillow；Linux/macOS 可用，Windows 可按命令手动执行）。

运行方式（在仓库根目录）：

```bash
python free-lunch-weibo-audit/scripts/evidence_sheet.py examples/evidence_sheet_demo.json
python free-lunch-weibo-audit/scripts/pair_compare.py --help
```

说明：

- 示例中的票据、学校、签名均为合成数据，仅演示配置格式与版式。
- 实际核查时，将 `crop` / `left` / `right` 改成原图上的相对坐标（0–1），并目检红框位置。
- 使用前请先执行 `python -m pip install -r requirements.txt`（证据拼图仅需 Pillow；兜底采集/登录另需 Playwright）。