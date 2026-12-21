#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
证据拼图生成器（免费午餐微博核查用）
用法: python evidence_sheet.py [--out output.jpg] config.json

依赖: Pillow (PIL)。无网络、无第三方 CLI 依赖。
配置字段见 references/evidence-sheet.md。
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------- 字体 ----------
FONT_CANDIDATES = [
    ("C:/Windows/Fonts/msyhbd.ttc", "C:/Windows/Fonts/msyh.ttc"),
    ("C:/Windows/Fonts/simhei.ttf", "C:/Windows/Fonts/simsun.ttc"),
    ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/PingFang.ttc"),
    ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",) * 2,
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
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


def text_size(draw, text, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if text_size(draw, cur + ch, font)[0] > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


# ---------- 相对坐标框 ----------


def rel_box(item, im):
    """返回相对坐标框。优先用 item['crop']=[x1,y1,x2,y2]（相对比例，人工给）；
    'auto':'bottom' 时退回底部条带（0.78–0.98），仅作初稿，必须目检。"""
    w, h = im.size
    if "crop" in item:
        x1, y1, x2, y2 = item["crop"]
        return (int(x1 * w), int(y1 * h), int(x2 * w), int(y2 * h))
    if item.get("auto") == "bottom":
        print(f"  ! {os.path.basename(item['image'])} 未指定 crop，使用底部条带初稿，请目检后改为显式坐标")
        b0, b1 = item.get("bottom", [0.78, 0.98])
        return (int(0.02 * w), int(b0 * h), int(0.99 * w), int(b1 * h))
    # 兜底：整图下部 1/5
    return (int(0.02 * w), int(0.80 * h), int(0.99 * w), int(0.98 * h))


# ---------- 卡片 ----------
def render_card(item, cw, theme, index):
    annotate = item.get("annotate", True)
    pad = 14 if annotate else 0
    content_w = cw - pad * 2
    im = Image.open(item["image"]).convert("RGB")
    scale = content_w / im.width
    img_h = max(1, int(im.height * scale))
    disp = im.resize((content_w, img_h), Image.LANCZOS)

    f_label = load_font(21, True)
    f_cap = load_font(20)
    cap_lines_tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    label = item.get("label", "") if annotate else ""
    meta = item.get("meta", "") if annotate else ""
    label_text = f"{label}   {meta}".strip()
    cap = item.get("caption", "") if annotate else ""

    # 红框
    if annotate and (cap or "crop" in item or item.get("auto")):
        bx1, by1, bx2, by2 = rel_box(item, im)
        print(f"  [{index + 1}] {os.path.basename(item['image'])} box=({bx1},{by1},{bx2},{by2}) / {im.width}x{im.height}")
        draw = ImageDraw.Draw(disp)
        draw.rectangle(
            [bx1 * scale, by1 * scale, bx2 * scale, by2 * scale],
            outline=theme["alert"], width=5,
        )
        # 放大区：默认与红框相同；可用 "zoom":[x1,y1,x2,y2]（相对）单独指定更小的区域，
        # 再配 "zoom_factor"（默认 3.0）得到真正的放大，而不是把整条横带原样铺满。
        if "zoom" in item:
            zx1, zy1, zx2, zy2 = item["zoom"]
            zbox = (int(zx1 * im.width), int(zy1 * im.height), int(zx2 * im.width), int(zy2 * im.height))
        else:
            zbox = (bx1, by1, bx2, by2)
        zoom_src = im.crop(zbox)
        zf = float(item.get("zoom_factor", max(1.0, content_w / max(1, zoom_src.width))))
        zw, zh = max(1, int(zoom_src.width * zf)), max(1, int(zoom_src.height * zf))
        if zh > 300:
            zw, zh = max(1, int(zw * 300 / zh)), 300
        zoom = zoom_src.resize((zw, zh), Image.LANCZOS)
        if zoom.width > content_w:
            anchor = item.get("zoom_anchor", "center")
            if anchor == "left":
                left = 0
            elif anchor == "right":
                left = zoom.width - content_w
            else:
                left = max(0, (zoom.width - content_w) // 2)
            zoom = zoom.crop((left, 0, left + content_w, zoom.height))
        elif zoom.width < content_w:
            canvas_z = Image.new("RGB", (content_w, zoom.height), "#FFFFFF")
            canvas_z.paste(zoom, ((content_w - zoom.width) // 2, 0))
            zoom = canvas_z
    else:
        zoom = None

    cap_lines = wrap(cap_lines_tmp, "▲ " + cap, f_cap, content_w) if cap else []
    cap_h = len(cap_lines) * 30 + (8 if cap_lines else 0)
    label_h = 34 if annotate else 0
    total_h = pad + label_h + img_h + (zoom.height + 16 if zoom else 0) + cap_h + pad

    card = Image.new("RGB", (cw, total_h), "#FFFFFF")
    d = ImageDraw.Draw(card)
    if annotate:
        d.rounded_rectangle([0, 0, cw - 1, total_h - 1], radius=8, outline="#D8D5CB", width=1)
        d.text((pad, pad - 2), label_text, font=f_label, fill=theme["main"])
    else:
        d.rectangle([0, 0, cw - 1, total_h - 1], outline="#D8D5CB", width=1)
    y = pad + label_h
    card.paste(disp, (pad, y))
    y += img_h
    if zoom:
        d.line([pad, y + 4, pad + content_w, y + 4], fill="#E6E2D8", width=1)
        y += 12
        card.paste(zoom, (pad, y))
        y += zoom.height + 4
    if cap_lines:
        y += 4
        for ln in cap_lines:
            d.text((pad, y), ln, font=f_cap, fill=theme["alert"])
            y += 30
    return card


def render_summary(summary, cw, ch, theme):
    pad = 20
    card = Image.new("RGB", (cw, ch), "#FFF8EC")
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=8, outline=theme["alert"], width=2)
    f_big = load_font(64, True)
    f_line = load_font(20)
    y = pad
    d.text((pad, y), summary.get("big", ""), font=f_big, fill=theme["alert"])
    y += 78
    for ln in summary.get("lines", []):
        for seg in wrap(d, ln, f_line, cw - pad * 2):
            d.text((pad, y), seg, font=f_line, fill="#23241F")
            y += 29
    y += 6
    for ln in summary.get("action", []) if isinstance(summary.get("action", []), list) else [summary.get("action", "")]:
        for seg in wrap(d, ln, f_line, cw - pad * 2):
            d.text((pad, y), seg, font=f_line, fill="#b8800c")
            y += 29
    if y < ch:
        d.rectangle([0, ch - 6, cw, ch], fill=theme["alert"])
    if summary.get("note"):
        ny = ch - 26 - 26 * len(wrap(d, summary["note"], f_line, cw - pad * 2))
        for seg in wrap(d, summary["note"], f_line, cw - pad * 2):
            d.text((pad, ny), seg, font=f_line, fill="#6B6A62")
            ny += 26
    return card


def main():
    ap = argparse.ArgumentParser(
        description="免费午餐微博核查 · 证据拼图 / 单点证据版式 A（依赖 Pillow）",
        epilog="配置字段见 references/evidence-sheet.md。",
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

    theme = {"main": "#2f8f6b", "alert": "#d05a52", "bg": "#F4F3EE"}
    theme.update(cfg.get("theme", {}))
    W = int(cfg.get("width", 1600))
    M = int(cfg.get("margin", 30))
    GAP = int(cfg.get("gap", 24))
    cw = int(cfg.get("card_width", (W - 2 * M - GAP) // 2))
    cols = 2 if cfg.get("annotate", True) else int(cfg.get("columns", 2))

    items = cfg.get("items", [])
    if not isinstance(items, list) or not items:
        ap.error("配置缺少 items 或 items 为空")
    for idx, it in enumerate(items, 1):
        if not isinstance(it, dict) or not it.get("image"):
            ap.error(f"items 第 {idx} 项缺少 image 字段")
        if not os.path.isabs(it["image"]):
            it["image"] = os.path.join(base, it["image"])
        if not os.path.isfile(it["image"]):
            ap.error(f"找不到图片（items 第 {idx} 项）: {it['image']}")
        crop = it.get("crop")
        if crop is not None and (not isinstance(crop, list) or len(crop) != 4 or not (0 <= crop[0] < crop[2] <= 1 and 0 <= crop[1] < crop[3] <= 1)):
            ap.error(f"items 第 {idx} 项 crop 必须是 [x1,y1,x2,y2] 且满足 0<=x1<x2<=1, 0<=y1<y2<=1")

    annotate = cfg.get("annotate", True)
    cards = []
    for it in items:
        it.setdefault("annotate", annotate)
        cards.append(render_card(it, cw, theme, len(cards)))
    if annotate and cfg.get("summary"):
        cards.append(None)  # placeholder, sized per row later

    # 分行
    rows = [cards[i:i + cols] for i in range(0, len(cards), cols)]
    header_h = 0
    if annotate:
        header_h = 96
    footer_lines = cfg.get("footer", []) if annotate else []
    f_foot = load_font(18)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    footer_h = (len(footer_lines) * 28 + 24) if footer_lines else 0

    # 每行高度
    row_hs = []
    for row in rows:
        hs = [c.height for c in row if c is not None]
        row_hs.append(max(hs) if hs else 0)

    # 汇总卡高度 = 所在行高（若单独一行则用最小 300）
    if annotate and cfg.get("summary"):
        idx = len(cards) - 1
        r = idx // cols
        if row_hs[r] < 300:
            row_hs[r] = 300
        summary_card = render_summary(cfg["summary"], cw, row_hs[r], theme)
    else:
        summary_card = None

    total_h = header_h + sum(row_hs) + GAP * max(0, len(rows) - 1) + 2 * M + footer_h
    canvas = Image.new("RGB", (W, total_h), theme["bg"])
    d = ImageDraw.Draw(canvas)

    if annotate:
        d.rectangle([0, 0, W, header_h], fill=theme["main"])
        d.text((M, 18), cfg.get("title", ""), font=load_font(40, True), fill="#FFFFFF")
        if cfg.get("subtitle"):
            d.text((M + 2, 64), cfg["subtitle"], font=load_font(20), fill="#E8F3EE")

    y = header_h + M
    ci = 0
    for ri, row in enumerate(rows):
        x = M
        for c in row:
            card = summary_card if (annotate and cfg.get("summary") and ci == len(cards) - 1) else c
            if card is not None:
                canvas.paste(card, (x, y))
            x += cw + GAP
            ci += 1
        y += row_hs[ri] + GAP

    if footer_lines:
        fy = total_h - footer_h + 12
        for ln in footer_lines:
            tw, _ = text_size(tmp, ln, f_foot)
            d.text(((W - tw) // 2, fy), ln, font=f_foot, fill="#6B6A62")
            fy += 28

    canvas.save(out, quality=92, subsampling=1)
    print(f"OK {out} {canvas.width}x{canvas.height} {os.path.getsize(out)/1024:.0f}KB")


if __name__ == "__main__":
    main()
