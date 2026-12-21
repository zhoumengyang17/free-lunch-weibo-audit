---
name: free-lunch-weibo-audit
license: MIT
description: >-
  Audit and issue handling for Free Lunch Fund school Weibo publicity.
  Volunteers/auditors check whether a school's meal (stock-out) and stock-in
  (purchasing) Weibo posts comply: posting timeliness, text-image consistency,
  arithmetic, photo reuse, receipts signed by both parties, diner counts,
  monthly balance, unit labels; and decide the mandated action (comment reminder
  / after a full week log to the work feedback form / screenshot + DM or
  @staff). Includes image-reading iron rules, misread ledger (dialect
  ingredients, small-print names, 2.80/2.90 digits), dialect synonym table and
  evidence-collage annotation specs (report + collage together; collages
  auto-embedded after the conclusion and issue list, one per group). Collection:
  read every post in the window (incl.
  text-only/video/repost/backfill/correction/income; never first page only or
  filtered by card type). Trigger words:
  免费午餐、学校微博核查/稽核/巡检、开餐微博、出库微博、入库微博、采购单与微博不符、出入库对不上、缺少票据、微博未更新、工作反馈表、微博公示是否规范、黄芽白/绍菜/蒜苗等方言食材、证据拼图、问题标注、签字空白、漏看微博、补发微博、陪餐费/抽检费收入。
compatibility: >-
  Requires a browser session logged in to m.weibo.cn; evidence and pipeline
  scripts need Python 3.9+ with Pillow (playwright and Microsoft Edge only
  for the fallback collector).
---

# Free Lunch School Weibo Audit and Issue Handling

Based on the "Free Lunch School Weibo Common Issue Handling Measures" (2023-02-07). This skill checks whether school Weibo publicity is compliant and prescribes the **mandated action** for each issue found — never invent handling methods on your own.

## Related reference files (read on demand)

- `references/publicity-standards.md` — basic Weibo publicity requirements: details of the four audit dimensions (posting timeliness, text-image consistency, arithmetic, photos) and stock-in/outbound Weibo examples. **Read before the actual post-by-post audit.**
- `references/issues.md` — quick reference table of the 16 common issue types and their handling. **Read when deciding how to handle a specific issue.**
- `references/ingredient-aliases.md` — **dialect/synonym ingredient table + look-alike character and easily confused digit table. Always check before reading images.**
- `references/recognition-cases.md` — **misread ledger (real cases: what was misread, how it was caught, which rule applies). Skim before starting each round.**
- `references/evidence-sheet.md` — **evidence collage layout and issue annotation spec (layout, colors, naming, checklist). Read before producing images.**
- `scripts/evidence_sheet.py` — collage script (PIL, no third-party dependencies) producing "card + red box + zoom strip + conclusion cell" from a JSON config.
- `scripts/pair_compare.py` — **same-screen comparison script** (PIL, no third-party dependencies): two crops of the same image enlarged side by side with "＝" in the middle, for conclusions that **must be proven side by side** — "contact person vs. receiver", "menu vs. consumed ingredients", "line item vs. same line on the receipt".
- `scripts/weibo_grab.py` — **full-collection script** (playwright + local Edge, fallback channel): pages through `getIndex`, **no card-type filtering** — text-only/video/repost/correction posts are all collected; outputs `weibo_<uid>.json` (mid, created_at, full text, pic_ids, card_type). When the browser plane is available prefer in-browser fetch; the logic is the same.
- `scripts/weibo_login.py` — **QR-code login script** (fallback channel): screenshots the Weibo login QR code for the user to scan, polls until login succeeds and stores cookies in the persistent profile / json for `weibo_grab.py` to reuse. Never type account credentials yourself.

## How to view a school's Weibo

When you need to actually open a school's Weibo, view a post/comment/image, prefer browser automation (built-in browser `omni_device_use` + `browser-operator`; older environments use Browser Use `computer_use_tool`'s `bu` plane). If blocked by Weibo login, captcha, QR scan etc., call `interaction.request_action` (type=browserControl) per the browser skill's rules and let the user take over — do not log in yourself.

**Collection channels and fallback (measured 2026-12-09)**:
- The list API `https://m.weibo.cn/api/container/getIndex?type=uid&value=<uid>&containerid=107603<uid>&page=<n>` must be fetched **inside a browser page** (with login cookie); direct PowerShell/requests calls always return HTTP 432 — a proven dead end, don't retry.
- **Logged-out (guest) state only returns the first page**, some accounts even 0 items; paging redirects to the login page. At that point **never silently downgrade to "audit the first page only"** — that is exactly what caused 3 missed posts on 2026-12-09.
- Fallback when the browser window is unavailable (`BrowserUse sending window is unavailable`, desktop authorization timeout): `scripts/weibo_grab.py` + `scripts/weibo_login.py` (playwright + local Edge channel, persistent profile keeps the login state). Login uses **QR scan**: the script screenshots the QR code for the user to scan, polls until login succeeds and saves cookies; never type credentials yourself.
- Single-post detail `https://m.weibo.cn/api/statuses/show?id=<mid>`; original image `https://wx1.sinaimg.cn/mw2000/<pic_id>.jpg` (Headers with `Referer: https://weibo.com/`).

## Collection completeness iron rules (every post must be read; mandatory since 2026-12-09)

> Background: on 2026-12-08 a kindergarten 11/24 balance was falsely flagged 130.90 yuan off (missed the amount on the 11/23 backfilled income post's image); on 2026-12-09 刚察 11/16–11/20 was called out by the user for **missing 3 posts entirely** (only fetched the first list page, and the script only accepted `card_type===9` cards). User's words: "每一个微博都要看啊". The following is mandatory process; violating it means redo.

1. **Enumerate everything, never just the first page**: page through until `created_at` is earlier than the window start; compare the API `total` with the actual collected count. **Every post in the window must be collected**; also fetch **opening/closing balance anchors** (nearest post with a balance before the window, and nearest after — one each) for closure verification — anchors are part of auditing the week itself and **do not count as "extension"**. Only when the week shows errors or contradictions are adjacent days re-checked post by post (see rule 6).
2. **Never filter by card type**: text-only (corrections/supplements/income/power-outage notices/grant arrivals), video, reposts, article cards are all posts — read each one. Filters like `card_type===9 && mblog` drop correction and income posts — **forbidden**.
3. **Income/correction posts: read the images and the amounts**: inspection-party payments, parent meal-companion fees, Party-member meal-companion fees, grants etc. are often **only in the images** (merchant receipts, bank slips) with no number in the text. Before judging any "balance difference", open every such post in the window and adjacent dates and read every image.
4. **Persist the collection list and reconcile it item by item with the report**: `weibo_<uid>.json` stores mid, created_at, full text, pic_ids, card_type and completeness metadata (logged in?, pages fetched, did we pass the window start?, API total, stop reason). **Every post (mblog) in the window** must have a place in the report (audit row or explanation row) — no silent skips. Count before delivery: **posts in window = audit rows + explanation rows** (non-post cards, out-of-window anchors/extensions counted separately and excluded from the equation).
5. **Window definition**: "last week/this week" = **natural week Monday to Sunday**, converted with a date tool — never "the last 7 days" (on 2026-12-08 长陔 took last week as 12/01–12/07, missing 11/30 and adding 12/07; the whole report's scope was voided and redone).
6. **Audit only the week asked; extend only when an issue appears (user-finalized 2026-12-09, replacing the earlier "single week must look back")**: by default audit only the user-specified week (including opening/closing balance anchors, rule 1). **Only when that week shows errors or contradictions** (balance doesn't close, stock-in vs stock-out mismatch, ingredient with no source, missing receipt etc.) are the adjacent days before and after **re-checked post by post** — backward to cover the purchasing cycle, forward to connect the balance chain, checking adjacent backfill/income posts. **If the week has no issue, no extension is needed** — no gratuitous look-back. Note: **anchor ≠ extension** — the opening balance verifies the first day's closure and belongs to auditing this week; extension treats adjacent days as audit targets read post by post.
7. **Completeness hard gate (no delivery if failed)**: when collection is incomplete — not logged in (guest), paging interrupted by login/432, never passed the window start, API total ≠ collected — `weibo_grab.py` marks `_INCOMPLETE` and exits non-zero. Then **never issue a "fully audited" conclusion, never deliver the report**; first fix login and re-collect, or state the gap and its impact to the user — **never treat the first page as everything**.
8. **Long posts: fetch full text; reposts: read the original; videos: watch content**: `isLongText` posts have truncated text — fetch the full text via `statuses/show?id=<mid>` (income/correction amounts often live in the long text); reposts must read the original (rt_text/rt_pics); video publicity must look at the video content/cover and text, not just the title.

## Image-reading iron rules (every round, violating means redo)

> Background: every word and number in a conclusion must trace back to an enlarged image. The 2026-12 retrospective found **3 image-reading errors in a single round** (黄芽白→"黄豆芽", 彭选镇→"彭远娥", 茭白 2.80→2.90), all from "glance at the whole image and conclude". The following is mandatory process.

### Rule 1: three zoom levels — never conclude from a 1x image
- **1x** only for locating (how many lines on this receipt, which section has the issue).
- **3x** to read a full row (name + spec + quantity + unit price + amount visible in one screen).
- **6x** to read key words (rare ingredient names, person names, decimals, digit runs), and **save as PNG to disk** — report and collage cite the same enlarged image.
- Thumbnails, phone screenshots, nine-grid collages **are never acceptable as evidence basis** ("豆腐泡" read as "豆角", "炒土豆丝" read as "炒干豆丝" all came this way).

### Rule 2: compute first, then read — use arithmetic to check your eyes
- Every row must satisfy **quantity × unit price = amount**; every receipt must satisfy **sum of items = page subtotal = grand total**; every day must satisfy **previous balance − today's expense = published balance**.
- If any derived number differs from the number read on the image by **even 1 cent**, you misread — **go back and re-read that row**; never let "close enough" pass.
- It works in reverse too: unit price read as 2.90 while the amount is 280.00 (2.90×100=290≠280) means the unit price must be **2.80** — arithmetic is the reader's validator.
- Typical confusions: 2.80/2.90, 3.80/3.30, 1.71/1.11, 11.40/11.00, 50/30, 100/10, 120/12, 8/6/9, 0.5/0.50.

### Rule 3: build a "baseline" for person names, headers, suppliers before comparing sheets
- **Deliverer, receiver, supplier, customer name** are usually constant across a batch of receipts. First pick the clearest sheet, read it at 6x to confirm and set the baseline, then compare the rest against it.
- On mismatch **suspect your own reading first** — don't jump to "someone changed / signed for someone else".
- Never complete person names by common-name association ("彭选镇" is not "彭远娥"); when unsure write `（待核）` (to verify), never a definite value.

### Rule 4: rare/dialect ingredient names — check the table first
- When you see an unfamiliar item name, **first check `references/ingredient-aliases.md`**, then decide whether it is a synonym.
- 赣/湘/粤/闽/川渝 supply notes are especially prone: **黄芽白/黄牙白/绍菜 = 大白菜 (napa cabbage)**, 蒜苗/蒜薹 = 蒜苔 (garlic scape), 茭笋/高笋 = 茭白 (water bamboo), 马蹄 = 荸荠 (water chestnut), 包菜/莲花白 = 甘蓝 (cabbage), 豆泡 = 油豆腐 (fried tofu).
- Look-alike is not the same thing: **黄豆芽 ≠ 黄芽白** (one is bean sprouts, one is napa cabbage); **蒜苗 (south = 蒜苔) ≠ 青蒜 (north 蒜苗)**; **裙带菜 ≠ 海带**; **杂骨 ≠ 排骨**. Before deciding, look at **photo shape + consumed weight + menu** together.
- A table hit is treated as a synonym, recorded in the report's "同物异名" (synonyms) section, **not judged as issue 8, no reminder**.

### Rule 5: five-way corroboration — no determination with any missing
Before judging "dish name wrong / text-image mismatch / stock-in vs stock-out mismatch", you must hold all of:
1. the **purchasing receipt** row (6x zoom);
2. the **stock-in post text** row;
3. the **stock-out post text** row (consumed ingredients);
4. the **menu** (post text or whiteboard/blackboard);
5. the **dish photo** (showing the ingredient's shape).

Only when all five exist and contradict each other may it enter the report; if any is missing → write "待核" (to verify) only, never "不符" (mismatch).
**Also check the reverse**: something on the menu but not in purchases — first consider "earlier stock / cross-day use / dialect name", then "missed purchase".

### Rule 6: OCR is an assistant, not evidence
- You may use `byted-mediakit-image`'s `image-ocr` (command `mediakit-cli image image-ocr --image-url <path or URL>`) for first-pass locating, but it misreads digits (57.60→57.50), misses small print, and scrambles table rows.
- **When OCR disagrees with arithmetic or with zoomed human reading, zoomed human reading + arithmetic always wins**; screenshot the disagreement for the record.
- When OCR is unavailable (no CLI/no network), crop and enlarge with PIL and read directly — still save to disk as evidence.

### Rule 7: 60-second pre-delivery self-check (no send if failed)
- [ ] **Collection completeness gate passed**: logged in, paged past the window start, API total matches actual, no `_INCOMPLETE` flag; otherwise delivery forbidden;
- [ ] **Completeness reconciliation**: every post in the window in the collection list (incl. text-only/video/repost/backfill/correction) has a place in the report; counts equal, no silent skips;
- [ ] **Every amount** in the report traces to a receipt row and satisfies `quantity×unit price=amount`;
- [ ] **Every person name/supplier** in the report was verified on ≥2 sheets with consistent spelling;
- [ ] **Every "mismatch/missing"** in the report passed Rule 5 five-way corroboration;
- [ ] **Every "balance difference/stock difference"** has been checked against income backfill posts (reading every image and amount) and opening stock before being characterized;
- [ ] All **rare ingredient names** passed `ingredient-aliases.md`;
- [ ] At least 2 enlarged images spot-checked to confirm red boxes/crops don't cut off key words;
- [ ] **Collage embedded with the reply**: when issues exist images are mandatory, placed after the conclusion and issue list, one image per group (≤2 per group), red boxes never cover text, image text matches the report verbatim;
- [ ] Where conclusions conflict with earlier user-facing conclusions, a "correction note" is written in the report and the old file is kept, not overwritten.

## Evidence collage and issue annotation (delivered by default with the report)

Default user expectation: **report + collage shipped together** — don't wait for the user to ask. Layout and parameters in `references/evidence-sheet.md`; key points:

- **Default triad**: ① HTML audit report; ② primary evidence collage (one per issue, 2-column card style, red box + zoom strip + conclusion cell); ③ single-point enlargements (6x) when needed.
- **Two-place comparison must use Layout C (mandatory since 2026-12-08)**: when a conclusion only holds by placing **two places on the same image** side by side — printed "联系人" (contact) vs handwritten "签收人" (receiver), stock-out menu vs consumed ingredient column, stock-in line item vs the same receipt line, unit price vs total, expected/actual diners vs meal photo — **must produce the "same-screen comparison version"** (A on the left, B on the right, "＝" + "same character/same row" in the middle) using `scripts/pair_compare.py`. Boxing only one place, or splitting into two separate cards, does not count as proof.
- **Only when the user explicitly says "just stitch them together"** produce a plain collage without red boxes or text (2 equal columns or vertical), keeping the receipt's own date info.
- **Annotation iron rules**: red boxes only box the evidence area and never cover text; the zoom strip must include both "the problem text itself + the blank/abnormal area" (e.g. "客户签收：" together with the blank to its right); captions state objective facts only ("blank", "unsigned", "12.00 yuan short") — no judgment words like "forged/violating".
- **Consistency**: dates, receipt numbers, amounts on the collage must match the report text verbatim; one collage explains one issue only.
- **Naming**: `学校_MMDD_问题_合并图.jpg`; plain collage `学校_MMDD-MMDD_N张XX.jpg`.
- **Spec**: width 1500–1600px, JPG q90–92, single file ≤3MB; must be legible on a phone for 12px small print like "客户签收".

### Delivery position and timing (user-finalized 2026-12-15, mandatory)

- **Auto-send when issues are found**: when this round has any A/B/C issue (including C-tier "comment only, no form"), the collage is **sent with the main reply** as soon as the audit ends — not waiting for the user to ask; saying "I'll send images if you want" is a violation.
- **Position after the answer text**: first the conclusion text (overall judgment + issue list numbered `A1/C1/C2`), then the collages **immediately after that text** in issue-number order; never at the top, never only inside the HTML report for the user to open.
- **Must be visible at a glance**: shown as **embedded images**, one collage per group, at most 2 per group; three side by side shrink to thumbnails and the red boxes become unreadable — a failed delivery.
- Keep the existing layout inside images (title strip + numbered card + red box + conclusion cell + footnote); **no long explanatory text added in the image** — explanations go in the reply text.

## Report shape (user hard requirement, finalized 2026-12-08)

- **Multi-school audits must be split into per-school volumes**: each school is its own section with **only one main table** inside (one school, one table), columns fixed as: Date | Publicity | Posted | Stock-in (amount·items·receipt) | Stock-out (diners | menu·consumed items) | Balance after stock-in | Audit conclusion. Below the table one line "本校结论" (this school's conclusion), followed by issue cards and evidence images. **No cross-school mixed tables, no splitting one school into multiple section tables** (v3 multi-table volumes were rejected; v5 one-table-per-school is the final form).
- Cross-school content (photo-duplication summary, tier summary, overall conclusion) goes only in the last section. Issue numbers carry a school prefix: 小学-A1, 幼儿-C1, 庄湾-A1.
- **Single-school reports also use one table**: overall table → issue cards (A/B/C tiers) → explanation items (observations not judged as issues) → backward trace/forward chain → rolling stock → method and version.
- **Version discipline**: revisions saved as `_v2/_v3…` (or date suffix); **historical versions always kept, never overwritten or deleted**. Withdrawn issues are changed in place to green "已核实排除" (verified and excluded) keeping the original number and withdrawal basis — never silently deleted; overview counts updated accordingly.
- Every amount, person name, and "mismatch" conclusion in the report must point to an enlarged image on disk; evidence images are delivered in the same batch as the report.

## Audit workflow

1. **Locate target and window**: confirm school name and Weibo homepage link; convert "last week/this week" to natural week (Mon–Sun) with a date tool. **By default audit only the specified week**; extend to adjacent days only when errors or contradictions appear (collection iron rule 6).
2. **Full collection**: per the "Collection completeness iron rules" page through every post in the window + opening/closing anchors (no card-type filtering), persist the list, reconcile counts; **do not proceed if the completeness gate fails**.
3. **Audit the four dimensions** (details in publicity-standards.md):
   - posting timeliness (meal posts daily, normally within 48 hours; stock-in posts whenever a purchase happens)
   - text-image consistency (stock-in text vs purchase receipt; stock-out text vs dish/ingredient photos)
   - arithmetic correctness (total = sum of ingredient prices; receipts complete with both signatures)
   - photo duplication (rice/ingredients have explicit stock-out quantities; menus and photos not reused)
4. **Read images**: re-check each at 3x/6x per "image-reading iron rules", save enlargements to disk, verify amounts arithmetically.
5. **Classify issues**: match findings against the 16 types in issues.md and determine the handling tier. Classify multiple issues separately; **synonyms and dialect names are not issues**; before judging balance/stock differences pass the "seven false-alarm categories".
6. **Produce evidence**: one annotated collage per issue (Layout A, see evidence-sheet.md); when a conclusion needs **two places on the same image side by side** (contact vs receiver, menu vs consumed ingredients etc.), switch to the **same-screen comparison version** (Layout C, `scripts/pair_compare.py`); plain collage on demand.
7. **Execute handling and record**: per the table below; when reporting or logging, include the full three feedback elements.
8. **Deliver**: first pass the completeness gate and reconciliation (posts in window = audit rows + explanation rows, every post has a place), then send report + collages + enlargements **in the same message**: the body starts with the conclusion and issue list, **collages embedded right after the list in A1, C1, C2 order** (see "Delivery position and timing"), and state whether earlier wrong conclusions were corrected and whether old versions are kept.

## Three handling tiers (core decision)

| Tier | Trigger | Action |
|---|---|---|
| **A comment reminder** (most cases) | correctable issues: general arithmetic, labels, amounts, missing receipts, minor text-image discrepancies | first **comment under that post**; from the reminder, **a full week with no reply and no correction** → log to the **work feedback form** |
| **B report to staff directly** (more severe) | doubts about ingredient quantities/prices; stock-out posts seriously inconsistent or non-compliant (e.g. no rice quantity published, repeated images); Weibo not updated for over a week or frequently backfilled | **screenshot + explanation**, **DM or @staff in the work group** |
| **C special handling** | few items belonging to neither A nor B | per that item's specific rule in issues.md (some not logged, some go directly to the feedback form, some not handled if consistent) |

Priority: first check **B-tier severe cases**; if none, follow **A-tier** comment reminder; items with their own special rules (items 2, 5, 12, 14, 16) follow their **C-tier** rule — don't apply the default flow.

## Three feedback/report elements (required in group or form)

1. **School name & link** (e.g. 四川省凉山州布拖县乐安镇小学〈补洛乡中央厨房〉＋ homepage link)
2. **Which post has the issue**: with a screenshot, or the post's publish date/time
3. **Specific issue details & handling progress** (e.g. no stock-in posts 11/24–11/26; comment already posted under the Weibo)

## Seven false-alarm categories (rule out before writing into the report)

1. **Negative balance**: first compute `previous balance − today's expense = today's balance`; as long as it closes day by day, a negative balance is usually **school advance payment, grant not yet arrived** — normal, do not separately judge issue 3 "monthly balance wrong" (2026-11 three schools all negative, all advance pending grant).
2. **Balance difference ≠ arithmetic error; check non-meal income first (incl. backfill posts)**: audit meal fees, meal-companion fees, Party-member companion meals, visitor meal fees, inspection-party payments are allowed "other receipts". **Amounts are often only in images** (payment receipt screenshots), no number in text; **backfill posts may fall outside the audit window** (e.g. 11/23 backfill affects 11/24 balance). Before judging tier A, read every income/backfill post in and around the window image by image. Three real false alarms: 小学 11/27 +66.00 = Party-member companion meal; 幼儿园 11/24 +130.90 = inspection payment 120.90 + Sep companion 5.00 + Oct companion 5.00 (read from three receipt images one by one); 金桥 11/13 +12.00.
3. **Synonyms/dialect names**: 黄芽白=大白菜, 蒜苗=蒜苔, 马蹄=荸荠 etc. are not "ingredients not matching the purchase receipt" (see `ingredient-aliases.md`).
4. **Centralized purchasing, cross-day use**: one purchase consumed over several days is not a "stock-in/out mismatch" (see issues.md item 9).
5. **End-of-window purchases not yet consumed**: vegetables bought on the last day of the window not showing stock-out within the window is normal — no issue, no observation item.
6. **Stamp attribution: identify it, but don't escalate on it**: the red star round stamp on delivery notes is usually the **supplier's** business stamp (text contains "××生鲜有限公司" "业务专用章", often overlapping the "送货人" field); only those naming the school or "收货专用章" are the school's stamp. But **"supplier stamp + receiver signature" is the normal complete form of a delivery note** — as long as the receiver field is signed and receipt number/total/items are complete, treat the receipt as complete; **never raise a doubt just because "no school stamp" or "receiver name equals printed contact"**. In 长陔 2026-11～12 the contact and receiver have always been the same name; all periods were compliant — don't escalate mid-way to "待核".
7. **Ledger stock "mismatch": check opening stock first**: before judging "stock should be X" you must trace the opening stock. Real false alarm: 小学 vinegar ledger wrote 12 bottles for 5 days straight, apparently "should be 11", but opening stock had 1 extra bottle: 1＋12−1＝12 was correct all along. **Without an opening number you may not judge stock wrong** — write "待核" only.

## Boundaries and notes

- Only audit, remind, record and report — **never fabricate, write in, or modify publicity content for the school**, never conclude forgery; quantity/price doubts are reported only, not characterized by you.
- **Before judging "stock-in vs stock-out mismatch" you must rule out "centralized purchasing, cross-day ingredient use"**. Schools commonly **purchase centrally, not daily**; one stock-in is consumed in batches over the following days (e.g. 9/29 purchase consumed 9/30); schools with multiple meals (three meals a day at school) may also purchase centrally including other meals' items (e.g. 鹤峰, 新晃). Hence **never judge issue 9 merely because "a day's purchase receipt doesn't match that day's stock-out item by item"**: trace stock-out posts forward for several days after the purchase (covering a purchasing cycle) and check whether the ingredients were used in later meals; **purchases on the window's last day not yet consumed inside the window are normal**. Until these objective reasons are verified and ruled out, only record — no reminder, no characterization (see issues.md item 9).
- Stock-in amounts omitting decimals etc.: if **receipt and Weibo share the same convention**, don't handle; log only when the two disagree.
- All time points ("a full week", "48 hours") follow the actual publish/reminder time; compute with a tool when needed, never estimate from memory.
- **External actions (comments, feedback form, DM, group @) always show the draft to the user first and send only after confirmation** — never send on the user's behalf.

## Changelog

- **2026-12-15 (delivery form finalized)**: user asked "this style of collage — next time there's an issue, send it to me automatically after the audit, placed after the answer". Added the mandatory **"Delivery position and timing"** section: when issues exist, images are auto-produced and sent with the main reply (any A/B/C tier, incl. C-tier comment-only-no-form); collages come **after the conclusion and issue list**, one per number in order; must be embedded and visible (one per group, ≤2 per group; three side by side shrinking to thumbnails forbidden); never just a path/attachment or only inside the HTML report. Step 8 of the workflow and the pre-delivery checklist updated accordingly.
- **2026-12-09 (review patch)**: full review pass fixed 8 gaps: ①**anchor ≠ extension** — opening/closing balance anchors are part of auditing this week (verifying first-day closure), not "extension", resolving the logical conflict between "only the specified week" and "daily balance closure check"; ②added the **collection completeness hard gate** (rule 7): not logged in / paging interrupted / not past window start / total mismatch → script marks `_INCOMPLETE` and exits non-zero, forbidding a "fully audited" conclusion; ③reconciliation equation limited to **mblog count in window**, non-post cards and out-of-window items counted separately; ④long posts must fetch full text via statuses/show, reposts read the original, videos watch content (rule 8); ⑤`weibo_grab.py` rewritten: completeness metadata + hard exit, full text for long posts, since_id paging fallback, short-date cross-year guard; ⑥`weibo_login.py` uses `api/config` to detect login, no hardcoded school uid; ⑦dead cross-references in issues.md / publicity-standards.md to "recognition of images, receipts and table text" changed to "image-reading iron rules"; ⑧both evidence scripts loudly warn when no CJK font exists, avoiding silent tofu boxes.
- **2026-12-09**: after 4 consecutive false alarms/misses on 12/08–12/09 added the **6 collection completeness iron rules** (full enumeration never first page only, no card_type filtering, income/correction posts must read images and amounts, persist list and reconcile item by item, "last week/this week" = natural week, audit only the asked week and extend only on issues). Causes: 刚察 11/16–11/20 fetched only the first page + `card_type===9` filter, **missing 3 posts**; 幼儿园 11/24 balance 130.90 false alarm (11/23 backfilled inspection fee 120.90 + companion 5×2 only in images). "Six false-alarm categories" expanded to **seven**: category 2 strengthened to "balance difference: check income backfill posts first (amounts in images, backfill outside window)", new category 7 "ledger stock: check opening stock first" (vinegar 12-bottle case). Added mandatory **"Report shape"** section: multi-school split by school, one overall table per school, historical versions never overwritten, withdrawn items changed to green "已核实排除" keeping the number. Collection channel fallback: when the browser window is unavailable use `scripts/weibo_grab.py` + `scripts/weibo_login.py` (playwright + local Edge + QR login); direct API access returns 432 — verified dead end. `recognition-cases.md` added section G with 4 process-level misreads; `ingredient-aliases.md` added 草果粉/草莓粉 and 生姜粉/生姜 shape-similar pair. **Same day the user further finalized: by default audit only the specified week; if that week has no issue, do not extend before/after; only on errors or contradictions re-check adjacent days** — replacing the earlier "single week must look back".
- **2026-12-08**: added **Layout C "same-screen comparison"** and `scripts/pair_compare.py`. Whenever a conclusion holds by "two places on the same image side by side" (contact/receiver, menu/consumed ingredients, item/receipt same line, unit price/total, expected-actual diners/meal photo), always produce Layout C — never box one place or split into two cards; both crops must include **field name + content + final stroke** (real lesson: cropping only "项英丹" cut the field name and the last stroke of "丹", the comparison failed and took two redo rounds). `references/evidence-sheet.md` sections renumbered 1–7, adding Layout C scenario table and config field table. Same day added category 6 of the "six false-alarm categories": **identify the stamp attribution but don't escalate** — supplier stamp + receiver signature is the normal complete receipt; receiver name equal to printed contact is a long-standing state of the receipt (长陔 every period), never escalate mid-way to "待核".
- **2026-12-04**: added the 7 **image-reading iron rules** (three zoom levels, arithmetic check, name baseline, dialect table first, five-way corroboration, OCR not evidence, 60-second pre-delivery self-check); added "five false-alarm categories" (negative balance = advance, non-meal income, synonyms, cross-day purchasing, end-of-window purchases); added `references/ingredient-aliases.md` (dialect synonyms + look-alike chars/digits), `references/recognition-cases.md` (incl. that day's 3 real misreads: 黄芽白/彭选镇/2.80), `references/evidence-sheet.md` (collage layout and annotation spec), `scripts/evidence_sheet.py` (collage script); issues.md item 15 added "customer signature field blank"; clarified "report + collage delivered together", plain collage only on explicit request.