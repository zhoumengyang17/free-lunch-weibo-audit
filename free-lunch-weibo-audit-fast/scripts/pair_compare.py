#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
同屏对照图生成器（免费午餐微博核查 · 版式 C）
用法: python pair_compare.py [--out output.jpg] config.json

用途：一条结论需要「同一张图上的两处」并排证明时（例如票据上方印刷的
「联系人」与底部手写的「签收人」同名；入库明细某行与票据同一行；菜谱与
消耗食材列），把两处裁切放大后左右并列，中间用「＝ / 同字」连接。

依赖: Pillow (PIL)。无网络依赖。
配置字段见 references/evidence-sheet.md「版式 C」。
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    ("C:/Windows/Fonts/msyhbd.ttc", "C:/Windows/Fonts/msyh.ttc"),
    ("C:/Windows/Fonts/simhei.ttf", "C:/Windows/Fonts/simsun.ttc"),
    ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/PingFang.ttc"),
    ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",) * 2,
    ("/usr/share/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
]


_FONT_WARNED = False


def load_font(size, bold=False):
    global _FONT_WARNED
    for pair in FONT_CANDIDATES:
        path = pair[0] if bold else (pair[1] if len(pair) > 1 else pair[0])
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    if not _FONT_WARNED:
        sys.stderr.write("警告：未找到中文字体（msyh/simhei/PingFang/wqy/NotoCJK），中文将渲染为方框！请安装 CJK 字体后重跑。\n")
        _FONT_WARNED = True
    return ImageFont.load_default()


def rel_crop(im, box):
    """relative [x1,y1,x2,y2] -> pixel box"""
    w, h = im.size
    x1, y1, x2, y2 = box
    return (int(x1 * w), int(y1 * h), int(x2 * w), int(y2 * h))


def fit(img, max_w, max_h):
    """等比缩放到 max_w 以内，且不超过 max_h；返回新图（不放大超过 max_w）"""
    s = max_w / img.width
    out = img.resize((max_w, max(1, int(img.height * s))), Image.LANCZOS)
    if out.height > max_h:
        s2 = max_h / out.height
        out = img.resize((max(1, int(out.width * s2)), max_h), Image.LANCZOS)
    return out


def main():
    ap = argparse.ArgumentParser(
        description="免费午餐微博核查 · 同屏对照 / 版式 C（依赖 Pillow）",
        epilog="配置字段见 references/evidence-sheet.md「版式 C」。",
    )
    ap.add_argument("config", help="JSON 配置文件路径（相对图片路径相对该文件所在目录解析）")
    ap.add_argument("-o", "--out", help="覆盖配置中的 out 输出路径")
    args = ap.parse_args()
    cfg_path = args.config
    try:
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except OSError as exc:
        ap.error(f"无法读取配置 {cfg_path}: {exc}")
    except json.JSONDecodeError as exc:
        ap.error(f"配置文件不是有效 JSON: {exc}")
    if not isinstance(cfg, dict):
        ap.error("配置文件顶层必须是 JSON 对象")

    base = os.path.dirname(os.path.abspath(cfg_path))
    out = args.out or cfg.get("out")
    if not out:
        ap.error("配置缺少 out 字段，或使用 --out 指定输出路径")
    if not os.path.isabs(out):
        out = os.path.join(base, out)
    parent = os.path.dirname(os.path.abspath(out))
    if parent:
        os.makedirs(parent, exist_ok=True)

    W = int(cfg.get("width", 1600))
    M = int(cfg.get("margin", 40))
    ROW_H = int(cfg.get("row_height", 236))
    theme = {"main": "#2f8f6b", "alert": "#d05a52", "bg": "#F4F3EE"}
    theme.update(cfg.get("theme", {}))

    main_c = theme["main"]
    alert = theme["alert"]
    bg = theme["bg"]
    ink = "#23241F"
    sub = "#6B6A62"

    rows = cfg.get("rows", [])
    if not isinstance(rows, list) or not rows:
        ap.error("配置缺少 rows 或 rows 为空")
    for idx, r in enumerate(rows, 1):
        if not isinstance(r, dict) or not r.get("image"):
            ap.error(f"rows 第 {idx} 项缺少 image 字段")
        if not os.path.isabs(r["image"]):
            r["image"] = os.path.join(base, r["image"])
        if not os.path.isfile(r["image"]):
            ap.error(f"找不到图片（rows 第 {idx} 项）: {r['image']}")
        for side in ("left", "right"):
            box = r.get(side)
            if not isinstance(box, list) or len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
                ap.error(f"rows 第 {idx} 项 {side} 必须是 [x1,y1,x2,y2] 且满足 0<=x1<x2<=1, 0<=y1<y2<=1")

    HEAD_H = int(cfg.get("head_height", 112))
    summary = cfg.get("summary") or {}
    FOOT_H = int(cfg.get("foot_height", 168)) if summary else 0
    GAP_TOP = 20

    total_h = HEAD_H + GAP_TOP + len(rows) * ROW_H + (20 + FOOT_H if summary else 20)
    cv = Image.new("RGB", (W, total_h), bg)
    d = ImageDraw.Draw(cv)

    # 顶栏
    d.rectangle([0, 0, W, HEAD_H], fill=main_c)
    d.text((M, 18), cfg.get("title", ""), font=load_font(34, True), fill="#FFFFFF")
    if cfg.get("subtitle"):
        d.text((M + 2, 66), cfg["subtitle"], font=load_font(20), fill="#E8F3EE")

    card_w = int((W - 2 * M - 72) / 2)   # 中间留 72 给「＝」
    inner_w = card_w - 40
    box_h = ROW_H - 80

    y = HEAD_H + GAP_TOP
    for r in rows:
        src = Image.open(r["image"]).convert("RGB")
        d.text((M, y + 4), r.get("label", ""), font=load_font(19, True), fill=ink)
        tag = cfg.get("column_note")
        if tag:
            d.text((M + int(card_w * 0.72), y + 6), tag, font=load_font(16), fill=sub)

        box_top = y + 34
        d.rounded_rectangle([M, box_top, M + card_w, box_top + box_h], radius=8,
                            outline="#D8D5CB", width=1, fill="#FFFFFF")
        rx = W - M - card_w
        d.rounded_rectangle([rx, box_top, rx + card_w, box_top + box_h], radius=8,
                            outline="#D8D5CB", width=1, fill="#FFFFFF")

        lc = src.crop(rel_crop(src, r["left"]))
        l2 = fit(lc, inner_w, box_h - 16)
        cv.paste(l2, (M + 20, box_top + (box_h - l2.height) // 2))

        rc = src.crop(rel_crop(src, r["right"]))
        r2 = fit(rc, inner_w, box_h - 16)
        cv.paste(r2, (rx + 20 + (inner_w - r2.width) // 2, box_top + (box_h - r2.height) // 2))

        d.text((M + card_w + 6, box_top + box_h // 3), cfg.get("mark", "＝"),
               font=load_font(46, True), fill=alert)
        if cfg.get("mark_note"):
            d.text((M + card_w - 2, box_top + box_h // 3 + 56), cfg["mark_note"],
                   font=load_font(18), fill=alert)
        y += ROW_H

    if summary:
        fy = HEAD_H + GAP_TOP + len(rows) * ROW_H + 20
        d.rounded_rectangle([M, fy, W - M, fy + FOOT_H - 30], radius=10,
                            outline=alert, width=2, fill="#FFF8EC")
        d.text((M + 22, fy + 16), summary.get("big", ""), font=load_font(46, True), fill=alert)
        ty = fy + 20
        for ln in summary.get("lines", []):
            d.text((M + 170, ty), ln, font=load_font(19), fill=ink)
            ty += 34
        if summary.get("note"):
            d.text((M + 170, fy + FOOT_H - 76), summary["note"], font=load_font(16), fill=sub)

    cv.save(out, quality=93, subsampling=1)
    print(f"OK {out} {cv.width}x{cv.height} {os.path.getsize(out) / 1024:.0f}KB")


if __name__ == "__main__":
    main()
