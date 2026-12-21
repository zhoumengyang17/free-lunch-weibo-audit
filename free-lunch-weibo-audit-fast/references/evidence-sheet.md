# Evidence Collage Layout and Issue Annotation Spec

> Default action: **report and collage delivered in the same batch** (the same message carries both the HTML report and the collages) — don't wait for the user to chase.
> Only when the user explicitly says "just stitch these images together" produce a **plain collage** (no red boxes, no text).

## 0. Delivery position and timing (user-finalized 2026-12-15, highest priority)

1. **Auto-produce images when issues exist**: any A/B/C tier (including C-tier comment-only-no-form) gets images; sent with the main reply as soon as the audit ends, without waiting for the user; no images when no issues.
2. **Placed after the answer text**: reply order = conclusion paragraph (overall judgment) → issue list (A1/C1/C2 one by one) → **collages one per number in order** → report file/notes. Never at the top, never only inside the HTML report.
3. **One image per group**: each collage is its own group, at most 2 per group; **three side by side shrink to thumbnails**, red boxes and 12px print unreadable — a non-delivery.
4. Keep Layout A inside images (title strip + numbered card + red box + conclusion cell + footnote), **no extra long text**; explanations go in the reply body.
5. Negative example (actually happened 2026-12-13): three collages crammed into one group — the user saw three few-dozen-pixel thumbnails and had to ask for the originals again — counted as a delivery failure.

## 1. Delivery combinations

| Scenario | Deliverables |
|---|---|
| Normal audit (issues found) | HTML report + **primary evidence collage** (1 per issue, 2-column card style, red box/zoom/conclusion cell) |
| Issue involves small print (signature field, amount, name) | above + **single-point 6x enlargement** (PNG, one spot per image) |
| User explicitly says "collage only" | plain collage (2 equal columns or vertical), no annotations |
| Needed for external sending (comment/feedback form) | save a separate "external version" collage: drop internal notes, keep objective facts |

File naming:

- Annotated: `学校_MMDD_问题简称_合并图.jpg` (e.g. `鲇鱼山中学_五张配送单客户签收栏空白_合并图.jpg`)
- Plain: `学校_MMDD-MMDD_N张XX.jpg` (e.g. `鲇鱼山中学_11月9日-13日_五张配送单.jpg`)
- Single-point enlargement: `学校_MMDD_部位_6x.png`

## 2. Layout A: annotated version (default)

```
┌───────────────────────────────────────────────┐
│ top bar (main color #2f8f6b, white text): school · date range · audit topic │
│ subtitle (gray): sheet count / total amount / auditor                       │
├───────────────┬───────────────────────────────┤
│ card 1        │ card 2                        │
│ ┌───────────┐ │ ┌───────────┐                 │
│ │ original  │ │ │ original  │                 │
│ │  ┏━━━━━┓  │ │ │  ┏━━━━━┓  │                 │
│ │  ┃red  ┃  │ │ │  ┃red  ┃  │                 │
│ │  ┗━━━━━┛  │ │ │  ┗━━━━━┛  │                 │
│ ├───────────┤ │ ├───────────┤                 │
│ │ zoom 3x   │ │ │ zoom 3x   │                 │
│ ├───────────┤ │ ├───────────┤                 │
│ │ ▲ red note│ │ │ ▲ red note│                 │
│ └───────────┘ │ └───────────┘                 │
├───────────────┼───────────────────────────────┤
│ card 3        │ card 4                        │
├───────────────┼───────────────────────────────┤
│ card 5        │ conclusion cell (big number + conclusion + suggested action) │
├───────────────┴───────────────────────────────┤
│ footer: audit basis / audit date / "volunteer audit draft, original prevails" │
└───────────────────────────────────────────────┘
```

Parameters (1600px wide basis):

- Canvas width **1600**; outer margin **30**; column gap **24**; card width = `(1600-60-24)/2 = 758`
- Card padding **14**; title strip height **40**; caption row **34**; card gap **24**
- Top bar height **92** (main title 40px bold + subtitle 20px)
- Red box line width **4–5px**, color `#d05a52`, radius 6; **no fill**
- Zoom strip: crop scaled to card width (about 2.5–4x), height **90–120**
- Conclusion cell: big number **64px** bold (e.g. `5 / 5`), 2–3 lines of 20px text below
- Footer 18px gray

Colors:

| Purpose | Value |
|---|---|
| Main (top bar/title) | `#2f8f6b` |
| Alert red (red box/issue note) | `#d05a52` |
| Amber (to verify/minor) | `#b8800c` |
| Paper background | `#F4F3EE` |
| Card background | `#FFFFFF` |
| Text | `#23241F` / secondary `#6B6A62` |

## 3. Layout B: plain collage (only on explicit user request)

- **2 equal columns** grid (for 5 sheets: 2+2+1, last centered or left-aligned), or **vertical strip** (900px wide, stacked).
- Only a **1px thin border** (`#D8D5CB`) and 24px spacing — **no red boxes, no text, no conclusion cell**.
- Keep the receipt's own info (date, number, amount); never crop off the header or signature field.
- Width **1600**, JPG q92; on a phone the dates of all 5 sheets must be distinguishable.

## 4. Layout C: same-screen comparison (two places on the same image side by side)

**When mandatory**: when a conclusion only holds by **two places on the same image**, don't box only one or split into two cards. Typical scenarios:

| Scenario | Left (A) | Right (B) |
|---|---|---|
| Receiver identity | printed "联系人：XXX" at top of receipt | handwritten signature in the bottom "签收人" field of the same receipt |
| Stock-in/out cross-check | a stock-in detail row (name/qty/amount) | the same row on the purchase receipt |
| Dish name characters | dish name in the stock-out menu | corresponding ingredient in the same post's "consumed ingredients" |
| Unit price anomaly | unit price/amount of a receipt row | the receipt total row or same detail row |
| Diner count anomaly | "expected/actual" in the stock-out post | diners visible in the dish photo (take the wide shot) |

**Layout**: canvas width 1600; a label above each row (date + receipt no. + amount); inside the row a left card (724 wide) holding the A crop enlarged, a right card for the B crop enlarged, connected by a red "＝" + small text "同字 / 同行 / 同一人"; bottom conclusion strip with big numbers (`4 / 4`, `0 / 4`).

**Iron rules**:

1. **Both sides must come from the same original image** (same receipt / same post / same day's photo); cross-image comparison is not this layout — use Layout A multi-card.
2. **Both crops must include "field name + content"**: the left must have the "联系人：" label and the name, the right "签收人：" and the handwritten signature; cropping to just the name and dropping the label leaves the reader unable to tell what is being compared (real lesson 2026-12: only "项英丹" three characters, label cut off, comparison invalid).
3. **Leave margin on both ends**; the final stroke of the signature must not be clipped by the card edge; eyeball the crops before producing.
4. State objective facts only ("same name same characters", "same row, consistent quantity"); whether it can be characterized goes on the line below, closing with "需向学校核实 / 暂不作定性" (needs school verification / no characterization for now).

**Script**: `python scripts/pair_compare.py config.json` (config fields in section 7).

## 5. Issue annotation iron rules

1. **One image, one issue**: one collage explains one matter (e.g. "customer signature field blank on all 5 sheets"), never mixed with other issues like "negative balance".
2. **Red box only on the evidence area**: box "field name + blank/abnormal area", never covering text, never the whole page.
3. **Zoom strip must show "text + blank" together**: e.g. "客户签收：" plus the blank to its right, so one glance shows "the place that should have text has none".
4. **Captions state objective facts only**: `红框处「客户签收」栏空白，5 张均无签字、无盖章`; **forbidden** to write "forged", "violating", "siphoned" and other judgment words.
5. **Numbers match the report character by character**: dates, receipt numbers, amounts on the collage must equal the report text; change one number and update both.
6. **No occlusion**: red boxes, zoom strips, text blocks must not cover the receipt's total row, receipt number, or signature field.
7. **Traceable**: each card's title strip states "date + receipt number (last 6 digits) + total"; footer states audit date and basis file.

## 6. Post-production checklist (tick each before sending)

- [ ] Count matches the report (5 sheets means 5, no more no less)
- [ ] Each card's date/number/amount matches the report character by character
- [ ] Red boxes positioned correctly — no wrong row, no neighbor column
- [ ] Zoom strip clearly shows key words ("客户签收", "2.80", "彭选镇")
- [ ] Caption has no typos, no judgment words
- [ ] Overall width ≥1500, file ≤3MB, opens directly in WeChat/phone
- [ ] Plain and annotated versions **not mixed** (either annotated or all plain)

## 7. Script usage

### 7.1 Layout A annotated: `evidence_sheet.py`

```bash
python scripts/evidence_sheet.py config.json
```

`config.json` example (five delivery notes with all signature fields blank):

```json
{
  "out": "鲇鱼山中学_五张配送单客户签收栏_合并图.jpg",
  "title": "鲇鱼山中学 · 11/09–11/13 配送单",
  "subtitle": "5 张单据 ｜ 合计 14,182.45 元 ｜ 核查点：客户签收栏",
  "footer": ["依据：免费午餐学校微博常见问题处理办法（2023-02-07）", "志愿核查底稿 · 以票据原件为准"],
  "theme": {"main": "#2f8f6b", "alert": "#d05a52", "bg": "#F4F3EE"},
  "items": [
    {
      "image": "img3/s1_1109_in_3.jpg",
      "label": "11/09 周日",
      "meta": "DD26110800007 ｜ 3,113.40 元",
      "crop": [0.02, 0.87, 0.99, 0.96],
      "zoom": [0.555, 0.894, 0.99, 0.935],
      "zoom_factor": 3.0,
      "zoom_anchor": "left",
      "caption": "红框处「客户签收」栏空白"
    }
  ],
  "summary": {
    "big": "5 / 5",
    "lines": ["五张配送单的客户签收栏均为空白", "收货人、单位领导栏亦无签字，无公章"],
    "action": ["按第 15 条「缺少票据」A 档：先评论区提醒"],
    "note": "核查范围：11/09–11/13 五张入库配送单；出库明细与菜品照片见同批核查报告。"
  }
}
```

Field descriptions:

| Field | Meaning |
|---|---|
| `crop` | **red box** relative coordinates `[x1,y1,x2,y2]` (0–1). **Must be given manually**; the script does no auto-detection |
| `zoom` | **zoom area** relative coordinates, usually a narrower strip than the red box containing only "field name + blank" |
| `zoom_factor` | zoom multiplier, default 3.0; 3–4x is enough for 12px small print like signature fields; don't exceed 5x (blurry) |
| `zoom_anchor` | which side to keep when the zoom width exceeds the card: `left` (for signature fields)/`center`/`right` |
| `caption` | red note — objective facts only |
| `summary` | conclusion cell: `big` big number, `lines` explanation, `action` handling, `note` bottom gray text |
| `annotate` | set `false` for a plain collage (ignores crop/caption/summary) |

**Experience locating the signature row**: the script does not guess rows (tried horizontal-line/text-density auto-locate — 2–3 of 5 sheets get the wrong box). The right way: crop the bottom 25% of the receipt and look, measure the relative y of the "客户签收：" row, then fill `crop`/`zoom`. This step is itself the visual check required by the "image-reading iron rules" and cannot be skipped.

### 7.2 Layout C same-screen comparison: `pair_compare.py`

```bash
python scripts/pair_compare.py config_pair.json
```

`config_pair.json` example (four receipts where "联系人" and "签收人" share the same name):

```json
{
  "out": "长陔小学_1201-1207_票据联系人印刷与签收人手写同名_对照图.jpg",
  "title": "长陔小学 · 12/01–12/07 四张采购票据 · 「联系人」与「签收人」同名核对",
  "subtitle": "左：票据印刷「联系人：项英丹」　右：「签收人」栏手写签名　同一张票据、同一屏对照",
  "column_note": "「联系人」印刷体 　→　 「签收人」手写体",
  "mark": "＝",
  "mark_note": "同字",
  "rows": [
    {
      "image": "img/t_1201_in_2.jpg",
      "label": "12/01 周二　YH261128000003　471.62 元",
      "left":  [0.4188, 0.2521, 0.6250, 0.2792],
      "right": [0.4469, 0.5938, 0.7203, 0.6500]
    }
  ],
  "summary": {
    "big": "4 / 4",
    "lines": ["四张票据「签收人」栏均有手写签名「项英丹」，与印刷的联系人同名同字；",
              "四张均盖供应商红色业务专用章，签名是否即收货人本人需向学校核实。"],
    "note": "依据：第 15 条「缺少票据」；志愿核查底稿 · 核查日 2026-12-08"
  }
}
```

| Field | Meaning |
|---|---|
| `left` / `right` | **relative coordinates** `[x1,y1,x2,y2]` of the two crops (0–1, relative to that original image's width/height). Must be given manually, and **both sides include the field label** |
| `label` | row label: date + receipt no. + amount, identical to the report |
| `column_note` | note at the right of the top row ("left = printed → right = handwritten") |
| `mark` / `mark_note` | center connector (default "＝") and small text below ("同字 / 同行 / 同一人") |
| `summary` | bottom conclusion strip: `big` big number, `lines` explanation, `note` basis line |
| `row_height` / `head_height` / `width` | layout parameters, default 236 / 112 / 1600, usually unchanged |

**Before producing**: crop both spots separately and look (`Image.crop` + 5×) to confirm "field label + content + final stroke" are all in frame, then fill the config. Crops tight to the card edge with the signature's final stroke clipped are the most common cause of rework.