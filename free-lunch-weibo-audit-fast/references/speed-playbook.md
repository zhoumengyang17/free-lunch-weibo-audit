# Fast Execution Manual (no iron rule is relaxed — only execution rounds compressed)

Four execution bottlenecks that made the original slow, and their replacements. The iron rules themselves (full collection, arithmetic verification, five-way corroboration, zoom-to-disk) are not reduced by a single item.

## 1. Batch image reading: contact-sheet locating → parallel batch reading → targeted zoom

The original Reads each full-size original one by one (37 images = 37 multimodal round trips). The fast edition uses three layers:

1. **Script layer (0 image reads)**: `audit_pipeline.py scan` first outputs dHash/MD5 duplicate conclusions; `sheets` outputs contact sheets with filename labels (9 cells per sheet, cell width 620px).
2. **Batch-read layer (few round trips)**: Read contact sheets to locate and classify — which cell is a receipt, which is a text detail, which is a dish/meal photo. **Send multiple Reads in the same message in parallel** (the tool supports parallel calls); dish/meal/ingredient photos only need "exists? what dish? consistent with the menu?", so the contact sheet suffices to conclude "photos complete"; same-layout text detail images read in batches.
3. **Close-read layer (key images only)**: the following must be read individually, and receipt rows/signature fields/small print must use `zoom` to produce 3x/6x PNGs on disk:
   - all purchase receipts (amounts, unit prices, quantities, receipt numbers, red stamps, receiver signature);
   - stock-in/stock-out text detail images (row-by-row numbers);
   - vouchers of income/correction/grant posts (amounts often only in images);
   - any cell on the contact sheet that is unclear, doubtful, or a dHash-hit pair.

**Forbidden**: using contact sheets (<1x) to characterize receipt amounts, names, signatures — rule 1 stands; contact sheets only replace "what is this image, does it need close reading" and confirm dish photo existence.

Budget reference: single school single week (10 posts, 35–40 images) — image-reading round trips should be ≤10: contact sheets 4–5 (parallelizable) + receipts/text close reads in parallel batches + zooms (parallelizable).

## 2. School baseline cache: reused across weeks, not built from zero

Each school keeps `<校名>_baseline.json` in the audit directory: built in the first round, read first in later rounds and incrementally updated:

```json
{
 "school": "刚察县藏城幼儿园", "uid": "8240793762", "enrolled": 304,
 "suppliers": [{"name": "××商贸", "stamp": "业务专用章", "receipt_style": "送(销)货单 蓝色手写"}],
 "signers": ["收货人签名基线（6x 确认过的写法）"],
 "dish_patterns": ["红烧肉常配土豆", "甜椒青笋常配牛肉片"],
 "aliases": {"圆红椒": "甜椒"},
 "posting_habit": "入库/出库当天 15:00–18:10 发布",
 "known_notes": ["菜谱写法从简，配肉配料不写全"],
 "updated": "2026-12-09"
}
```

- Name/supplier comparison: against the baseline first — match passes (Rule 3's "baseline" holds across weeks); **mismatch only then escalates to close reading**, and first suspect your own reading.
- The baseline only speeds up comparison — **it never replaces checking each current-week receipt**; amounts and signatures must be looked at in the current week's images every week.
- At week's end write newly confirmed spellings/habits back to the baseline (save a new version or update the `updated` field; historical reports never overwritten).

## 3. Browser and command-line discipline

- **Collection**: loop-fetch all pages + anchors + long-post full text inside one `tab.evaluate`, returning an aggregate JSON — not one tool call per page. `getIndex` returns `{ok,data:{cardlistInfo,cards}}`; `statuses/show?id=<mid>` returns the object itself (no data wrapper).
- **Layout check**: validate reports locally with `report_gen.py --check` (tag closure + local references exist) — **no repeated browser reloads**. When visual confirmation is truly needed, screenshot only — **don't getState the whole accessibility tree** (one report ≈1700 nodes, pure waste); at most one screenshot for final.
- **Opening local files**: `createBrowserTab` does not accept `file://` — create a blank tab then `goto`.
- **PowerShell**: multi-line Python always Write to a `.py` then `python file.py`; **`python -c` inline multi-line is forbidden** (quotes always break). Direct m.weibo.cn API calls (requests/PowerShell) = HTTP 432 dead end — don't try.
- **Download/compute**: all through `audit_pipeline.py` — don't hand-write throwaway scripts reinventing the wheel.

## 4. Report in one shot

- Data first into `report_data.json` (structure in report_gen.py header comment); `report_gen.py --check` produces the final HTML in one pass; the final CSS is built in — no hand-written HTML, no style tuning.
- Eight-section structure unchanged: conclusion overview → one table per school → issue cards (A/B/C) + explanation items → anchors and out-of-window → count reconciliation → differences vs old version (if any) → method and version → receipt index. Omit the difference section when a single school has no old version to compare.
- Evidence collages still use `evidence_sheet.py` / `pair_compare.py` (Layout A/C spec in evidence-sheet.md), delivered together with the report.

## 5. Round budget (single school single week reference)

| Stage | Original typical | Fast-edition target |
|---|---|---|
| Collection (browser) | one call per page ×4–6 | 1–2 evaluate calls |
| Download + dedupe + recompute | multiple throwaway scripts over rounds | pipeline 3 subcommands, 1–2 rounds |
| Image reading | 35–55 individual reads | ≤10 (contact sheets + parallel batches + targeted zooms) |
| Report | hand-written HTML + multiple browser checks | JSON + generator 1 round + local check |
| Delivery | — | report + collages together, 1 round |

Accuracy gates (completeness reconciliation, 60-second self-check) are never skipped; only repeated round trips are cut.