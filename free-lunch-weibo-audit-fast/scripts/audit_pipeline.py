#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
免费午餐微博核查 · 提速版本地流水线（一次脚本跑完下载/查重/联络表/复算/放大）
==========================================================================
子命令：
  download  从采集清单并行下载全部原图（ThreadPool，Referer 带 weibo.com）
  scan      全目录 dHash(8x8) 两两比对 + MD5，输出 dupes.json（距离0且MD5同=同图）
  sheets    生成带文件名标签的联络表（批量定位/批量确认菜品照，不作定性依据）
  calc      Decimal 复算：数量×单价=金额、逐项和=票合计、票和=日合计、余额链
  zoom      裁剪放大落盘 PNG（6x 关键字证据）

设计原则：所有确定性计算一律进脚本，一次跑完；agent 只读脚本结论 + 少量关键放大图。
依赖：Pillow（PIL）。全部命令把结果落盘 JSON/PNG，供报告与拼图直接引用。
"""
import argparse
import hashlib
import itertools
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal

from PIL import Image, ImageDraw, ImageFont

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
FONT_CANDIDATES = [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def get_font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    print("警告：未找到 CJK 字体，标签可能显示为方框；请安装微软雅黑/黑体。", file=sys.stderr)
    return ImageFont.load_default()


def load_rows(path):
    j = json.load(open(path, encoding="utf-8"))
    if isinstance(j, dict):
        return j.get("rows") or j.get("posts") or j.get("items") or []
    return j


# ---------- download ----------

def dl_one(pid, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest, "skip"
    url = f"https://wx1.sinaimg.cn/mw2000/{pid}.jpg"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://weibo.com/"})
    for k in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            if len(data) < 100:
                raise IOError("too small")
            open(dest, "wb").write(data)
            return dest, f"ok {len(data)}B"
        except Exception as e:
            err = str(e)
    return dest, f"FAIL {err}"


def cmd_download(a):
    rows = load_rows(a.json)
    os.makedirs(a.out, exist_ok=True)
    jobs = []
    for it in rows:
        pics = it.get("pics") or it.get("pic_ids") or []
        tag = it.get("tag") or it.get("mid") or "img"
        for i, pid in enumerate(pics, 1):
            jobs.append((pid, os.path.join(a.out, f"{tag}_{i}.jpg")))
    fails = []
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(dl_one, p, d) for p, d in jobs]
        for f in as_completed(futs):
            dest, st = f.result()
            if st.startswith("FAIL"):
                fails.append((dest, st))
    print(f"下载 {len(jobs)} 张 -> {a.out}；失败 {len(fails)}")
    for d, s in fails:
        print(" ", d, s, file=sys.stderr)
    sys.exit(3 if fails else 0)


# ---------- scan (dHash + MD5) ----------

def dhash(path):
    im = Image.open(path).convert("L").resize((9, 8), Image.LANCZOS)
    px = im.tobytes()
    bits = 0
    for y in range(8):
        for x in range(8):
            bits = (bits << 1) | (1 if px[y * 9 + x] > px[y * 9 + x + 1] else 0)
    return bits


def cmd_scan(a):
    files = sorted(os.path.join(a.dir, f) for f in os.listdir(a.dir)
                   if f.lower().endswith((".jpg", ".jpeg", ".png")))
    info = {}
    for p in files:
        info[p] = {"dhash": dhash(p), "md5": hashlib.md5(open(p, "rb").read()).hexdigest(),
                   "bytes": os.path.getsize(p)}
    pairs = []
    for p1, p2 in itertools.combinations(files, 2):
        d = (info[p1]["dhash"] ^ info[p2]["dhash"]).bit_count()
        if d <= a.threshold:
            same = d == 0 and info[p1]["md5"] == info[p2]["md5"]
            pairs.append({"a": os.path.basename(p1), "b": os.path.basename(p2),
                          "dhash_dist": d, "md5_equal": info[p1]["md5"] == info[p2]["md5"],
                          "identical": same,
                          "bytes": [info[p1]["bytes"], info[p2]["bytes"]]})
    pairs.sort(key=lambda x: x["dhash_dist"])
    out = {"image_count": len(files), "threshold": a.threshold, "pairs": pairs,
           "identical_pairs": [p for p in pairs if p["identical"]]}
    dest = a.out or os.path.join(a.dir, "dupes.json")
    json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(files)} 张两两比对完成；dist<= {a.threshold} 共 {len(pairs)} 对，"
          f"完全同图 {len(out['identical_pairs'])} 对 -> {dest}")
    for p in out["identical_pairs"]:
        print("  同图:", p["a"], "=", p["b"], "bytes", p["bytes"])


# ---------- sheets (contact sheets) ----------

def cmd_sheets(a):
    files = sorted(os.path.join(a.dir, f) for f in os.listdir(a.dir)
                   if f.lower().endswith((".jpg", ".jpeg", ".png")))
    os.makedirs(a.out, exist_ok=True)
    font = get_font(20)
    lab = 30
    made = []
    for si in range(0, len(files), a.per):
        chunk = files[si:si + a.per]
        cols = min(a.cols, len(chunk))
        rows_n = (len(chunk) + cols - 1) // cols
        # 统一单元格：等宽缩放，高度取该批最大
        cells = []
        for p in chunk:
            im = Image.open(p).convert("RGB")
            w, h = im.size
            nh = int(h * a.cell / w)
            cells.append(im.resize((a.cell, nh), Image.LANCZOS))
        ch = max(c.size[1] for c in cells) + lab
        sheet = Image.new("RGB", (cols * a.cell + (cols + 1) * 8,
                                  rows_n * ch + (rows_n + 1) * 8), "white")
        dr = ImageDraw.Draw(sheet)
        for i, (p, im) in enumerate(zip(chunk, cells)):
            x = 8 + (i % cols) * (a.cell + 8)
            y = 8 + (i // cols) * (ch + 8)
            dr.text((x + 2, y + 3), os.path.basename(p), fill=(30, 30, 30), font=font)
            sheet.paste(im, (x, y + lab))
        name = os.path.join(a.out, f"sheet_{si // a.per + 1:02d}.jpg")
        sheet.save(name, quality=90)
        made.append(name)
    print(f"联络表 {len(made)} 张 -> {a.out}（仅用于定位与批量确认，定性仍需 zoom 放大）")


# ---------- calc (Decimal) ----------

D = lambda v: Decimal(str(v))
CENT = Decimal("0.01")


def cmd_calc(a):
    data = json.load(open(a.json, encoding="utf-8"))
    errors, checks = [], 0
    for day in data.get("days", []):
        date = day.get("date", "?")
        rsum = Decimal("0")
        for r in day.get("receipts", []):
            isum = Decimal("0")
            for it in r.get("items", []):
                checks += 1
                calc = (D(it["qty"]) * D(it["price"])).quantize(CENT)
                isum += D(it["amount"])
                if calc != D(it["amount"]):
                    errors.append(f"{date} 票{r.get('no')} {it.get('name')}: "
                                  f"{it['qty']}×{it['price']}={calc} ≠ 票面 {it['amount']}")
            if "claimed_total" in r:
                checks += 1
                if isum.quantize(CENT) != D(r["claimed_total"]):
                    errors.append(f"{date} 票{r.get('no')} 逐项和 {isum} ≠ 票合计 {r['claimed_total']}")
            rsum += D(r.get("claimed_total", isum))
        if "claimed_total" in day:
            checks += 1
            if rsum.quantize(CENT) != D(day["claimed_total"]):
                errors.append(f"{date} 票合计之和 {rsum} ≠ 公示日合计 {day['claimed_total']}")
        if "balance_prev" in day and "balance_claimed" in day:
            checks += 1
            spend = D(day.get("claimed_total", rsum))
            bc = (D(day["balance_prev"]) - spend).quantize(CENT)
            if bc != D(day["balance_claimed"]):
                errors.append(f"{date} 余额链 {day['balance_prev']}−{spend}={bc} ≠ 公示 {day['balance_claimed']}")
    out = {"checks": checks, "errors": errors, "pass": not errors}
    dest = a.out or "calc_report.json"
    json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"复算 {checks} 项，差异 {len(errors)} 处 -> {dest}")
    for e in errors:
        print("  ✗", e)
    sys.exit(0 if not errors else 3)


# ---------- zoom ----------

def cmd_zoom(a):
    im = Image.open(a.img).convert("RGB")
    box = tuple(int(v) for v in a.box.split(","))
    crop = im.crop(box)
    crop = crop.resize((int(crop.width * a.scale), int(crop.height * a.scale)), Image.LANCZOS)
    crop.save(a.out)
    print(f"{a.img} {box} ×{a.scale} -> {a.out} ({crop.width}×{crop.height})")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("download"); p.add_argument("--json", required=True); p.add_argument("--out", default="img"); p.add_argument("--workers", type=int, default=8); p.set_defaults(fn=cmd_download)
    p = sub.add_parser("scan"); p.add_argument("--dir", required=True); p.add_argument("--threshold", type=int, default=8); p.add_argument("--out"); p.set_defaults(fn=cmd_scan)
    p = sub.add_parser("sheets"); p.add_argument("--dir", required=True); p.add_argument("--out", default="sheets"); p.add_argument("--cols", type=int, default=3); p.add_argument("--cell", type=int, default=620); p.add_argument("--per", type=int, default=9); p.set_defaults(fn=cmd_sheets)
    p = sub.add_parser("calc"); p.add_argument("--json", required=True); p.add_argument("--out"); p.set_defaults(fn=cmd_calc)
    p = sub.add_parser("zoom"); p.add_argument("--img", required=True); p.add_argument("--box", required=True, help="x1,y1,x2,y2"); p.add_argument("--scale", type=float, default=6); p.add_argument("--out", required=True); p.set_defaults(fn=cmd_zoom)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
