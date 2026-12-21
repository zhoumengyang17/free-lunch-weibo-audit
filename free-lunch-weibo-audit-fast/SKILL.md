---
name: free-lunch-weibo-audit-fast
license: MIT
description: >-
  Free Lunch school Weibo publicity audit — fast edition. The same audit iron
  rules and handling rules as free-lunch-weibo-audit (full collection without
  filtering, arithmetic checks, five-way corroboration, A/B/C handling, report +
  collage delivered together, collage auto-embedded after the conclusion with
  the reply), but compresses execution rounds through a batch pipeline: one
  evaluate collects everything, audit_pipeline.py downloads in parallel +
  dHash/MD5 duplicate detection + contact sheets + Decimal recomputation +
  targeted zoom, contact-sheet-guided parallel batch reading, close reading only
  for receipts/digits/signatures, school baseline cached across weeks,
  report_gen.py turns data into validated HTML. Trigger words:
  免费午餐提速版、微博核查提速/快速核查、批量多校巡检、用提速版核查学校微博; when the user names this skill or asks
  for the fast version, it takes precedence over the original. The original
  skill is untouched; both editions share identical conclusion standards.
compatibility: >-
  Requires a browser session logged in to m.weibo.cn; scripts need Python
  3.9+ with Pillow (playwright and Microsoft Edge only for the fallback
  collector).
---

# Free Lunch School Weibo Audit — Fast Edition

Based on the "Free Lunch School Weibo Common Issue Handling Measures" (2023-02-07). **Audit standards, iron rules and handling are identical to the original free-lunch-weibo-audit**; this edition only changes execution: deterministic work runs once in scripts, image reading is layered and batched, the report template is produced in one shot. Read `references/speed-playbook.md` first for execution details.

## Reference files (same source as the original; read on demand)

- `references/speed-playbook.md` — **fast execution manual: three-layer batch image reading, school baseline cache, browser/command-line discipline, round budget. Read first.**
- `references/publicity-standards.md` — four-dimension publicity audit details and examples. Read before the post-by-post audit.
- `references/issues.md` — quick reference for the 16 issue types. Read when judging a specific issue.
- `references/ingredient-aliases.md` — dialect synonyms + look-alike characters/digits table. Always check before reading images.
- `references/recognition-cases.md` — misread ledger. Skim before starting.
- `references/evidence-sheet.md` — evidence collage layout and annotation spec. Read before producing images.

## Scripts

- `scripts/audit_pipeline.py` — **local pipeline** (PIL + stdlib): `download` fetches originals in parallel; `scan` pairwise dHash + MD5 → dupes.json; `sheets` contact sheets; `calc` Decimal recomputation (row/receipt/day/balance chain; non-zero exit on discrepancy); `zoom` crops and enlarges to disk.
- `scripts/report_gen.py` — **report generator**: report_data.json → final-layout HTML (eight sections, one table per school, issue cards, evidence images); `--check` locally validates tag closure and local references, replacing browser verification.
- `scripts/evidence_sheet.py` / `scripts/pair_compare.py` — evidence collage (Layout A) / same-screen comparison (Layout C), same as the original.
- `scripts/weibo_grab.py` / `scripts/weibo_login.py` — fallback collection (playwright + local Edge + QR login), used only when the browser window is unavailable; the completeness hard gate is the same as the original.

## Audit workflow (fast edition)

1. **Locate target and window**: school, UID, homepage link; "last week/this week" = natural week Mon–Sun, converted with a date tool. By default audit only the specified week; extend to adjacent days only on errors. First read the school baseline `<校名>_baseline.json` (if any).
2. **Collect everything in one pass**: open `https://m.weibo.cn/u/<uid>` in the built-in browser, confirm `api/config` login:true; **loop inside a single `tab.evaluate`** fetching `getIndex` page by page until before the window start + opening/closing anchors + `statuses/show` full text for long posts, return an aggregate JSON to `weibo_<uid>.json` (mid, created_at, full text, pics, card_type, completeness metadata). No card-type filtering; text-only/video/repost/correction/income posts all collected. API shapes: `getIndex`→`{ok,data:{cardlistInfo,cards}}`; `statuses/show`→the object itself. Direct API access = 432 dead end.
3. **Run the pipeline in one round** (write `.py` or call scripts directly; `python -c` inline multi-line is forbidden):
   - `audit_pipeline.py download --json weibo_<uid>.json --out img`
   - `audit_pipeline.py scan --dir img` → dupes.json (distance 0 and same MD5 = same image; pairs ≤8 manually confirmed whether same-layout text images)
   - `audit_pipeline.py sheets --dir img --out sheets`
4. **Layered image reading** (see speed-playbook §1): Read contact sheets to locate and classify (parallelizable); dish/meal/ingredient photos need only existence and dish type confirmed on the contact sheet; **receipts, text detail images, income vouchers must be read individually in close-up**, key rows/signatures/small print `zoom` 3x/6x to disk. Check the aliases table before reading; match names/suppliers against the baseline first.
5. **Recompute**: turn row-by-row readings into an items JSON; `audit_pipeline.py calc` checks quantity×unit price=amount, item sum=receipt total, receipt sum=day total, previous balance−expense=published balance; 1 cent off → re-read that row. Monthly anchor closes with "last month balance + grant − expense = month-end balance".
6. **Classify issues**: match against issues.md for A/B/C tier; pass the "seven false-alarm categories" first (negative balance = advance, balance difference → check income backfill posts first, synonyms, centralized purchase cross-day use, end-of-window not yet consumed, supplier stamp + signature = complete, stock → check opening stock first). Five-way corroboration — no characterization with any missing.
7. **Produce report and evidence**: data into report_data.json → `report_gen.py --check` outputs HTML in one shot; issue collages with evidence_sheet.py (Layout A), same-image two-place comparisons with pair_compare.py (Layout C); plain collage only on explicit request. Naming `学校_MMDD_问题_合并图.jpg`.
8. **Gate + delivery**: after the self-check below, report + collages + key enlargements **delivered together**; **body starts with the conclusion and issue list, collages embedded right after the list in A1/C1/C2 order** (one per group, ≤2 per group; three side by side shrinking to thumbnails forbidden; never just a path or only inside the HTML report). External actions (comment/DM/group @) get draft text only, sent after user confirmation.

## Collage delivery position (finalized 2026-12-15, same rule as the original)

- When issues are found (any A/B/C tier, incl. C-tier comment-only-no-form) **images are auto-produced and sent with the main reply** — don't wait for the user; no images when no issues.
- Position **after the conclusion and issue list**, one per issue number in order; keep Layout A inside images, no extra long text.
- **Must be visible at a glance**: one collage per group, at most 2 per group; three side by side = thumbnail unreadable = failed delivery.

## Iron rules (same as the original; violating means redo)

**Collection completeness**: page through to before the window start — never only the first page; never filter by card_type; income/correction posts must read every image and amount (amounts often only in images); persist the list and reconcile — **posts in window = audit rows + explanation rows**, every post has a place; anchors (one opening and one closing balance) are part of auditing this week, not extension; not logged in / paging interrupted / window not covered → mark `_INCOMPLETE`, **forbidden to deliver a "fully audited" conclusion**. Long posts fetch full text, reposts read the original, videos watch content.

**Image-reading**: characterization requires 3x for rows, 6x for key words saved as PNG; contact sheets/thumbnails only for locating and confirming photo existence, **never as the basis for amounts/names/signatures**; compute first then read — 1 cent off means re-read; names/suppliers build a baseline first (reusable across weeks) then compare — suspect your own reading first on mismatch, mark "（待核）" when unsure; rare ingredient names check the aliases table first; judging "mismatch" requires five-way corroboration (receipt row + stock-in text + stock-out text + menu + dish photo) all present and mutually contradictory; OCR only for locating — when it conflicts with arithmetic/zoomed human reading, the latter wins.

**Pre-delivery self-check**: completeness gate and count reconciliation pass; every amount traces to a receipt row with arithmetic holding; every name verified on ≥2 sheets or consistent with the baseline; every "mismatch" passed five-way corroboration; balance/stock differences ruled out against income backfill posts and opening stock; rare ingredient names passed the table; 2 enlarged images spot-checked for key words not cropped; where conclusions conflict with history, write a correction note, **keep old versions, save the new by date**.

## Three handling tiers (same as the original)

| Tier | Trigger | Action |
|---|---|---|
| A comment reminder | general arithmetic/labels/amounts/missing receipt/minor text-image discrepancy | comment reminder first; a full week with no reply and no correction → log to the work feedback form |
| B direct report | quantity/price doubts; stock-out posts seriously inconsistent or non-compliant (no rice quantity, repeated images); over a week not updated or frequent backfill | screenshot + explanation, DM or group @staff |
| C special handling | issues.md items 2, 5, 12, 14, 16 etc. with their own rules | per that rule, not the default flow |

Bring the three report elements: school name + link; which post (screenshot or publish time); issue details + progress.

## Boundaries

- Only audit, remind, record, report; never fabricate/write in publicity for the school, never conclude forgery.
- Before judging "stock-in vs stock-out mismatch" rule out centralized purchasing and cross-day use; purchases on the window's last day not yet consumed are normal.
- Decimal omissions where receipt and Weibo share the same convention are not handled.
- Time points (48 hours, a full week) are computed by tool from actual publish time.
- External actions always show draft text first and send only after confirmation.