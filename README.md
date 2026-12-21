# free-lunch-weibo-audit

**English** | [简体中文](README.zh-CN.md)

[![CI](https://github.com/zhoumengyang17/free-lunch-weibo-audit/actions/workflows/ci.yml/badge.svg)](https://github.com/zhoumengyang17/free-lunch-weibo-audit/actions/workflows/ci.yml) [![License](https://img.shields.io/github/license/zhoumengyang17/free-lunch-weibo-audit)](LICENSE) [![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-2ea44f.svg)](https://zhoumengyang17.github.io/free-lunch-weibo-audit/)

**Project homepage**: <https://zhoumengyang17.github.io/free-lunch-weibo-audit/>

![Audit workflow overview](docs/assets/workflow-overview.png)

<sub>Workflow overview (schematic). The rendered evidence-sheet example uses synthetic data only: `docs/assets/evidence-sheet-demo.png`.</sub>

An AI Agent Skill package for auditing school Weibo publicity posts of the Free Lunch program (免费午餐基金). It helps volunteers and auditors check whether a school's "meal serving" (stock-out) and "stock-in" (purchase) posts on Weibo are compliant, and gives handling recommendations according to the rules.

Basis: *Handling Rules for Common Issues in Free Lunch School Weibo Posts* (《免费午餐学校微博常见问题处理办法》, 2023-02-07).

The repository ships two editions with identical audit criteria and non-negotiable rules — pick by scenario:

| Skill | Scenario | Highlights |
| --- | --- | --- |
| [`free-lunch-weibo-audit`](free-lunch-weibo-audit/SKILL.md) | Routine single-school audit | Standard workflow: collect everything → read every image → verify calculations → report + evidence sheets |
| [`free-lunch-weibo-audit-fast`](free-lunch-weibo-audit-fast/SKILL.md) | Batch multi-school inspection, efficiency-oriented | Fast pipeline: collect all at once, batch download & dedupe via script, Decimal re-calculation, templated reports; the standard edition stays untouched |

## Capabilities

- **Four audit dimensions**: publishing timeliness, image–text consistency, calculation accuracy, photo duplication
- **A / B / C handling tiers** for **16 common issue types** (comment reminder, direct escalation, special handling)
- **Image-reading rules**: three-level zoom, calculate before reading, name baseline, dialect synonyms for the same item, five-way cross-check
- **Evidence sheets**: single-point evidence sheet (layout A) and same-screen comparison (layout C)
- **Report formats**: one volume per school for multi-school audits, one table per school, historical versions never overwritten
- **Seven easy-to-misreport cases**: negative balance, non-meal income, same item under different names, centralized purchases used across days, etc.

## Repository layout

```
free-lunch-weibo-audit/
├── README.md                               # English (this file)
├── README.zh-CN.md                         # 简体中文
├── LICENSE                                 # MIT
├── requirements.txt                        # Pillow + playwright (fallback collector only)
├── requirements-dev.txt                    # Pillow + PyYAML for tests
├── CONTRIBUTING.md / CODE_OF_CONDUCT.md / SECURITY.md
├── docs/
│   ├── index.html                          # GitHub Pages landing page
│   └── assets/                             # workflow overview + synthetic evidence-sheet demo
├── examples/                               # synthetic runnable evidence-sheet config
├── tests/test_repo.py                      # frontmatter / shared-file / CLI / render tests
├── .github/                                # CI, Issue forms and PR template
├── .claude-plugin/
│   └── marketplace.json                    # Claude Code plugin marketplace manifest
├── free-lunch-weibo-audit/                 # standard edition
│   ├── SKILL.md
│   ├── references/
│   │   ├── publicity-standards.md          # four-dimension audit rules
│   │   ├── issues.md                       # quick reference for 16 issue types
│   │   ├── ingredient-aliases.md           # dialect / alias table
│   │   ├── recognition-cases.md            # image-reading error log
│   │   └── evidence-sheet.md               # evidence sheet layout spec
│   └── scripts/
│       ├── evidence_sheet.py               # evidence sheet (layout A)
│       ├── pair_compare.py                 # same-screen comparison (layout C)
│       ├── weibo_grab.py                   # fallback full collection
│       └── weibo_login.py                  # QR-code login (fallback)
└── free-lunch-weibo-audit-fast/            # fast edition
    ├── SKILL.md
    ├── references/
    │   ├── speed-playbook.md               # fast-execution playbook
    │   └── ... (same as the standard edition)
    └── scripts/
        ├── audit_pipeline.py               # download / dedupe / contact sheet / re-calc / zoom
        ├── report_gen.py                   # report_data.json → HTML report
        └── ... (sheet & collection scripts as in the standard edition)
```

## Install

### Claude Code (plugin marketplace, recommended)

```text
/plugin marketplace add zhoumengyang17/free-lunch-weibo-audit
/plugin install free-lunch-weibo-audit@free-lunch-weibo-audit
```

### Download packaged skills (no git required)

Open the [Releases page](https://github.com/zhoumengyang17/free-lunch-weibo-audit/releases/latest) and download the ready-to-use packages:

- `free-lunch-weibo-audit-all.zip` — both skills (the archive top level holds the two skill folders directly; unzip into your skills directory)
- `free-lunch-weibo-audit.zip` — standard edition
- `free-lunch-weibo-audit-fast.zip` — fast edition
- Documentation: `README.zh-CN.md`, `README.md`, `LICENSE`, `requirements.txt`
- `SHA256SUMS.txt` — checksums for verifying the zip packages

```bash
# both skills (unzip into the user-level skills directory)
unzip free-lunch-weibo-audit-all.zip -d ~/.claude/skills/
# or ~/.agents/skills/
```

Windows PowerShell:

```powershell
Expand-Archive .\free-lunch-weibo-audit-all.zip -DestinationPath "$env:USERPROFILE\.claude\skills"
```

Unzip a package and copy its folder into your client's skills directory (`~/.agents/skills/` or `~/.claude/skills/`), or use the skill directory directly as a Claude Code plugin source.

### Manual install

Copy the skill folder(s) you need into your agent's skills directory, for example:

```bash
# user-level skills directory (pick the one your client uses)
~/.agents/skills/free-lunch-weibo-audit
~/.agents/skills/free-lunch-weibo-audit-fast
```

Or drop the two folders `free-lunch-weibo-audit/` and `free-lunch-weibo-audit-fast/` directly into your client's skills directory (Doubao Work / Claude Code / Codex, etc.).

## Dependencies

```bash
python -m pip install -r requirements.txt
```

- Python 3.9+, `Pillow` (evidence sheets, cropping/zooming, pipeline)
- `playwright` (fallback collection only when the browser is unavailable)
- Collecting from Weibo requires being logged in to `m.weibo.cn` in the browser (scripts never accept account/password; QR-code login only)

## Triggers

Mention keywords such as 「免费午餐」, 「学校微博核查」, 「开餐微博」, 「出库微博」, 「入库微博」, 「证据拼图」 or 「工作反馈表」 in the conversation; name the "fast edition" or ask for quick / batch audits to prefer `free-lunch-weibo-audit-fast`.

## Development & tests

```bash
python -m pip install -r requirements-dev.txt
python -m compileall -q free-lunch-weibo-audit free-lunch-weibo-audit-fast
python -m unittest discover -s tests -v
```

The test suite checks both SKILL.md frontmatter files, byte-identical shared references/scripts across editions, CLI `--help` and error handling, and renders the evidence-sheet and pair-compare layouts with Pillow using synthetic images. See [`examples/README.md`](examples/README.md) for a runnable synthetic example.

## Contributing

Please read [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) and [`SECURITY.md`](SECURITY.md) before opening an issue or pull request. Never upload real school/student photos, receipts, cookies or account data; use synthetic or redacted material.

## Boundaries

- Only audits, reminds, records and escalates — never fabricates, backfills or edits a school's publicity content, and never invents findings
- External actions (comments, feedback forms, direct messages, @-mentions in group chats) only produce draft text for a human to confirm and send; nothing is sent automatically