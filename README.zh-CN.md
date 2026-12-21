# free-lunch-weibo-audit

[English](README.md) | 简体中文

[![CI](https://github.com/zhoumengyang17/free-lunch-weibo-audit/actions/workflows/ci.yml/badge.svg)](https://github.com/zhoumengyang17/free-lunch-weibo-audit/actions/workflows/ci.yml) [![License](https://img.shields.io/github/license/zhoumengyang17/free-lunch-weibo-audit)](LICENSE) [![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-2ea44f.svg)](https://zhoumengyang17.github.io/free-lunch-weibo-audit/)

**项目主页**：<https://zhoumengyang17.github.io/free-lunch-weibo-audit/>

![核查工作流示意图](docs/assets/workflow-overview.png)

<sub>工作流示意图；证据拼图示例输出（合成数据）见 `docs/assets/evidence-sheet-demo.png`。</sub>

免费午餐基金学校微博公示核查技能包（AI Agent Skill）。用于志愿者 / 稽核人员核查学校在微博发布的开餐（出库）、入库（采购）公示是否合规，并按规定给出处置建议。

依据：《免费午餐学校微博常见问题处理办法》（2023-02-07）。

本仓库包含两个技能：标准版与提速版，核查口径与铁律完全一致，按场景选用：

| 技能 | 适用场景 | 特点 |
| --- | --- | --- |
| [`free-lunch-weibo-audit`](free-lunch-weibo-audit/SKILL.md) | 日常单校核查 | 标准流程：全量采集 → 逐张读图 → 核算 → 出报告与证据拼图 |
| [`free-lunch-weibo-audit-fast`](free-lunch-weibo-audit-fast/SKILL.md) | 批量多校巡检、追求效率 | 提速流水线：一次采全、脚本批量下载查重、Decimal 复算、模板化出报告；原版保留不动 |

## 能力覆盖

- **四个核查维度**：发布及时性、图文一致、计算是否正确、照片是否重复
- **16 类常见问题** 的 A / B / C 三档处置（评论提醒、直接上报、特殊处理）
- **读图识别铁律**：三级放大、先算后读、人名基线、方言同物异名、五方印证
- **证据拼图**：单点证据拼图（版式 A）与同屏对照（版式 C）
- **报告形态**：多校按学校分册、一校一表、历史版本不覆盖
- **容易误报的七类情形**：负余额、非餐费收入、同物异名、集中采购跨日使用等

## 目录结构

```
free-lunch-weibo-audit/
├── README.md                               # English
├── README.zh-CN.md                         # 简体中文（本文件）
├── LICENSE                                 # MIT
├── requirements.txt                        # Pillow + playwright（仅兜底采集需要）
├── requirements-dev.txt                    # Pillow + PyYAML（测试用）
├── CONTRIBUTING.md / CODE_OF_CONDUCT.md / SECURITY.md
├── docs/
│   ├── index.html                          # GitHub Pages 项目主页
│   └── assets/                             # 工作流示意图 + 合成证据拼图示例
├── examples/                               # 可直接运行的合成示例配置
├── tests/test_repo.py                      # frontmatter / 共享文件 / CLI / 渲染测试
├── .github/                                # CI、Issue 表单与 PR 模板
├── .claude-plugin/
│   └── marketplace.json                    # Claude Code 插件市场清单
├── free-lunch-weibo-audit/                 # 标准版
│   ├── SKILL.md
│   ├── references/
│   │   ├── publicity-standards.md          # 公示四维核查细则
│   │   ├── issues.md                       # 16 类问题处置速查
│   │   ├── ingredient-aliases.md           # 方言/同物异名对照表
│   │   ├── recognition-cases.md            # 读图识别错例台账
│   │   └── evidence-sheet.md               # 证据拼图版式规范
│   └── scripts/
│       ├── evidence_sheet.py               # 证据拼图（版式 A）
│       ├── pair_compare.py                 # 同屏对照（版式 C）
│       ├── weibo_grab.py                   # 兜底全量采集
│       └── weibo_login.py                  # 扫码登录（兜底）
└── free-lunch-weibo-audit-fast/            # 提速版
    ├── SKILL.md
    ├── references/
    │   ├── speed-playbook.md               # 提速执行手册
    │   └── ...（其余同标准版）
    └── scripts/
        ├── audit_pipeline.py               # 下载 / 查重 / 联络表 / 复算 / 放大
        ├── report_gen.py                   # report_data.json → HTML 报告
        └── ...（拼图与采集脚本同标准版）
```

## 安装

### Claude Code 插件市场（推荐）

```text
/plugin marketplace add zhoumengyang17/free-lunch-weibo-audit
/plugin install free-lunch-weibo-audit@free-lunch-weibo-audit
```

### 下载技能包（无需 git）

打开 [Releases 页面](https://github.com/zhoumengyang17/free-lunch-weibo-audit/releases/latest) 下载即用压缩包：

- `free-lunch-weibo-audit-all.zip` — 两个技能（压缩包顶层直接是两个技能文件夹，解压到 skills 目录即可使用）
- `free-lunch-weibo-audit.zip` — 标准版
- `free-lunch-weibo-audit-fast.zip` — 提速版
- 说明文档：`README.zh-CN.md`、`README.md`、`LICENSE`、`requirements.txt`
- `SHA256SUMS.txt` — 压缩包 SHA-256 校验值

```bash
# 两个技能（解压到用户级技能目录）
unzip free-lunch-weibo-audit-all.zip -d ~/.claude/skills/
# 或 ~/.agents/skills/
```

Windows PowerShell：

```powershell
Expand-Archive .\free-lunch-weibo-audit-all.zip -DestinationPath "$env:USERPROFILE\.claude\skills"
```

解压后把文件夹复制到所用客户端的 skills 目录（`~/.agents/skills/` 或 `~/.claude/skills/`），也可以直接把技能目录作为 Claude Code 插件源使用。

### 手动安装

把需要的技能文件夹复制到你的 Agent 技能目录，例如：

```bash
# 用户级技能目录（按你的客户端选择其一）
~/.agents/skills/free-lunch-weibo-audit
~/.agents/skills/free-lunch-weibo-audit-fast
```

或将 `free-lunch-weibo-audit/`、`free-lunch-weibo-audit-fast/` 两个文件夹直接放入你所用客户端（如豆包办公 / Claude Code / Codex 等）的 skills 目录。

## 依赖

```bash
python -m pip install -r requirements.txt
```

- Python 3.9+，`Pillow`（拼图、裁切放大、流水线）
- `playwright`（仅浏览器不可用时的兜底采集）
- 采集微博需在浏览器中登录 `m.weibo.cn`（脚本不接收账号密码，仅支持扫码登录）

## 触发方式

在对话中提及「免费午餐」「学校微博核查」「开餐微博」「出库微博」「入库微博」「证据拼图」「工作反馈表」等关键词即可触发；点名「提速版」或要求快速/批量核查时优先使用 `free-lunch-weibo-audit-fast`。

## 开发与测试

```bash
python -m pip install -r requirements-dev.txt
python -m compileall -q free-lunch-weibo-audit free-lunch-weibo-audit-fast
python -m unittest discover -s tests -v
```

参与贡献前请阅读 [`CONTRIBUTING.md`](CONTRIBUTING.md)、[`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) 与 [`SECURITY.md`](SECURITY.md)。请勿上传真实学校 / 学生的照片、票据、cookies 或账号信息，示例仅使用合成或脱敏数据。

## 边界

- 只做核查、提醒、记录与上报，不替学校编造、补写或修改公示内容，不下造假结论
- 对外动作（评论、反馈表、私信、群内 @ 工作人员）只输出文案，经人工确认后再发，不代发