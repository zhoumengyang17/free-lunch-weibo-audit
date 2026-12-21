# Misread Ledger (real cases — skim before starting work)

> Every entry is a mistake that **actually happened and actually affected a report conclusion** — not hypothetical. A quick scan before reading images avoids 80% of rework.
> Format: **what was misread → how it was caught → which rule now prevents it**.

## A. Ingredient names (highest incidence)

### A1. 「黄芽白（外地）」 read as 「黄豆芽」 (2026-12-04, 鲇鱼山中学 11/09 delivery note)
- **Error**: delivery note item 5 `黄芽白（外地）50 斤 × 2.66 = 133.00` was read as "黄豆芽" in a whole-image speed read, and the report stated "bean sprouts vs cabbage one up one down, to verify".
- **Caught**: the user pointed out "黄芽白 = napa cabbage, common in Cantonese/Gan/Xiang"; then 6x zoom on three places (delivery note, stock-in detail, stock-out detail) confirmed all wrote "黄芽白", with unit price 2.66 yuan/jin, 50 jin, 133 yuan — bean sprouts can't be that price, cabbage fits.
- **Prevention**: Rule 4 "check `ingredient-aliases.md` first" + Rule 2 "unit price × quantity infers the category" + Rule 5 "five-way corroboration". A table hit is treated as a synonym — **not judged as issue 8**.
- **Cost**: the whole observation item was voided; report reissued as v2 correction.

### A2. 「豆腐泡」 read as 「豆角」 (2026-11, thumbnail audit)
- **Error**: nine-grid thumbnail too small — "豆腐泡 8 斤" read as "豆角 8 斤".
- **Caught**: HD original at 4x showed "豆腐泡"; also 8 jin of green beans didn't match that day's menu (no bean dish).
- **Prevention**: Rule 1 "never conclude from 1x" + Rule 5 "cross-check menu/photo".

### A3. 「炒土豆丝」 read as 「炒干豆丝」 (2026-11, 长陔 11/18)
- **Error**: reading the menu row by character shape, "土豆丝" read as "干豆丝", nearly judging "wrong dish name".
- **Caught**: mw2000 original checked character by character; that day consumed "土豆 10 斤" and the photo shows thin yellow shreds.
- **Prevention**: Rule 5 "menu row + consumed ingredients + photo three-way corroboration" — no report entry unless all three hold.

### A4. 「草果粉」 read as 「草莓粉」, 「生姜粉 25.00 元/包」 read as 「生姜 5.00 元/斤」 (2026-12-08, 刚察 11/20 stock-in)
- **Error**: small-print seasoning speed-read; "草果粉 50.00" read as "草莓粉"; another row "生姜粉 25.00 元/包" read as "生姜 5.00 元/斤" or "生粉".
- **Caught**: 6x zoom confirmed "草果粉" (草果 is a braising spice — school canteens never buy strawberry powder); ginger powder is priced per 包 — a different line item from ginger per 斤.
- **Prevention**: Rule 1 "key words at 6x" + Rule 4 "check the table first" + common-sense check (canteen purchasing合理性). **Powder seasonings (草果粉/生姜粉/花椒粉) and raw ingredients (草果/生姜/花椒) are different line items — one in 包/袋, one in 斤; never merge or substitute.**

## B. Person names / headers

### B1. 「彭选镇」 read as 「彭远娥」 (2026-12-04, 鲇鱼山 5 delivery notes)
- **Error**: the "送货人" field on 5 notes is small print; completed by common-name association to "彭远娥".
- **Caught**: after the user asked to "merge the images and send them", 5x zoom showed the three characters "彭选镇"; all 5 notes match exactly (same person).
- **Prevention**: Rule 3 "build a baseline before comparing" + "never complete names by common-name association; mark 待核 when unsure".
- **Cost**: v1 report already sent; v2 correction needed.

### B2. Receiver / unit-leader field: "blank" vs "too faint"
- **Error**: thermal paper is faint — once read "signed but very faint" as "blank".
- **Prevention**: adjust contrast + 6x zoom before judging; also look for pen impressions (indent/ink ghost visible when zoomed). If still unsure write "疑似空白（待核）" (suspected blank, to verify).

## C. Digits / amounts

### C1. 茭白 unit price 「2.80」 read as 「2.90」 (2026-12-04, 金桥小学 11/13 stock-out)
- **Error**: `茭白 100 斤 × 2.90 = 290.00`, actual receipt `2.80 × 100 = 280.00` — 10 yuan off.
- **Caught**: item sum differed from the published total by 10.00 → re-checked the row; 2.90×100=290 doesn't match the receipt amount 280, proving the unit price is 2.80.
- **Prevention**: Rule 2 "compute first, then read" — **arithmetic is the reader's validator**; even 1 cent off means re-read.

### C2. OCR read 「57.60」 as 「57.50」 (2026-11, purchase receipt)
- **Error**: copied OCR output directly; total off by 0.10.
- **Prevention**: Rule 6 "OCR is an assistant only" — anything recomputable goes by quantity×unit price / item sum.

### C3. 「50 斤」 seen as 「30 斤」, 「100」 as 「10」
- **Prevention**: digits must be read at 6x; also back-calculate from amount (amount÷unit price=quantity) — both must agree.

## D. Layout / structure misjudgment

### D1. Dashed table misjudged as "receipt truncated"
- **Error**: thermal-paper tables use dot-matrix dashed separators that look like half a cropped image in a thumbnail; once thought "receipt incomplete".
- **Prevention**: first check all four edges and the footer of the whole receipt (total row, signature field present?), then judge completeness; dashes are not crop marks.

### D2. Multiple receipts in one image treated as one
- **Error**: one post attached 2 receipt images; after downloading in order, the two totals were summed as one.
- **Prevention**: name with `_1/_2` indexes; build an independent "receipt number — total" ledger per sheet before summing.

### D3. Comparison image cropped to the name and cut off the field label (2026-12-08, 长陔 12/01–12/07 receipt)
- **Error**: making the "contact vs receiver" comparison, the left crop started after "联系人：", leaving only "项英丹"; the right crop cut the last stroke "丹" at the card edge. The two text blocks didn't show "what is being compared".
- **Prevention**: both crops in a comparison **must include field name + content + final stroke**; before producing, crop the boxes separately and zoom to check (`Image.crop` + 5×) that "联系人：项英丹" and "签收人：项英丹" are complete with margin after the last stroke of the signature, then write into `pair_compare.py`'s `left`/`right`. Prefer extra margin; never crop tight to the characters.

## G. Process-level misreads (missed posts and false alarms, 2026-12-08～09 — more serious than a misread character)

> Not "misread a character" but **didn't look at what should be looked at, didn't check what should be checked** — directly wrong conclusions, repeatedly corrected by the user. Must-read before starting.

### G1. Only the first list page + card-type filter → missed 3 posts (2026-12-09, 刚察 11/16–11/20)
- **Error**: collection script only accepted `card_type===9 && mblog` cards and only page 1; text-only/backfill/correction posts in the window skipped; report covered only 10 posts. User: "你这是漏看了一条吗？你整整漏看了三条啊，每一个微博都要看啊。"
- **Prevention**: SKILL.md "Collection completeness iron rules" 1/2/4 — page through everything, no card-type filter, persist list and reconcile item by item. **This was the 4th such error in that period — the most serious kind.**

### G2. Balance difference judged A directly without checking income backfill posts (2026-12-08, three schools 11/23–11/27, 3 in a row)
- **Error**: 小学 11/27 balance "66.00 over" and 幼儿园 11/24 "130.90 over" both written as tier-A arithmetic error. In fact 66.00 = that day's Party-member companion-meal income; 130.90 = 11/23 backfilled inspection payment 120.90 + Sep companion 5.00 + Oct companion 5.00 — **amounts all inside payment-receipt images, no number in the text**, and the backfill post fell outside the audit window.
- **Caught**: user pointed out twice "没问题，你能不能好好看"; after opening the three merchant receipt images one by one and reading the amounts, 30,394.10＋130.90−416.84＝30,108.16 matched the published balance — withdrawn.
- **Prevention**: SKILL.md "seven false-alarm categories" #2 + collection rule 3 — **before judging a balance difference, read every income/backfill post in and around the window image by image for amounts**.

### G3. Ledger stock "should be 11, wrote 12" wrongly flagged, without checking opening stock (2026-12-08, 小学 vinegar)
- **Error**: vinegar ledger wrote 12 bottles for 5 days; judged "should be 11" from "purchased 12 − consumed 1". In fact opening stock had 1 extra bottle: 1＋12−1＝12 was correct.
- **Prevention**: "seven false-alarm categories" #7 — **without an opening number you may not judge stock wrong**.

### G4. "Last week" taken as the last 7 days (2026-12-08, 长陔)
- **Error**: 12/08 was a Tuesday; "last week" should be natural week 11/30–12/06; taken as 12/01–12/07, missing 11/30 and adding 12/07 — whole report voided and redone.
- **Prevention**: collection rule 5 — "last week/this week" = natural week Mon–Sun, converted with a date tool.

## E. Root-cause summary (why we keep erring)

1. **Whole-image speed reading**: "roughly looking" at 1x, filling look-alike characters from imagination.
2. **Common-sense completion**: guessing ingredient names by "common canteen dishes" (sprouts, beans, potato) instead of reading the characters.
3. **Trusting OCR**: copying OCR's 0.9 confidence without recomputing.
4. **Not doing arithmetic**: no verification after reading; errors go unnoticed.
5. **Single-sheet isolation**: concluding from one sheet without cross-sheet/cross-day comparison.
6. **Lazy collection**: only first page, card-type filter, posts not read (G1).
7. **Jumping to characterization**: balance/stock differences judged A without checking income backfill posts or opening stock (G2/G3).

## F. 30-second pre-work scan checklist

- [ ] Window definition correct? "last week/this week" = natural week, converted with a date tool?
- [ ] Collection complete? Paged through everything, no card-type filter, list count reconciled with report?
- [ ] Which sheets to read today? List receipt numbers, sheet count, each total first
- [ ] Any rare/dialect ingredient names? Check `ingredient-aliases.md` first
- [ ] Which field holds names/headers? Find the clearest sheet to build a baseline
- [ ] Has each sheet's "item sum = total" been computed?
- [ ] Any income/backfill posts? Amounts read from images? Opening stock available?
- [ ] Any conclusions corrected by the user in the previous round/version? Re-check those first this round