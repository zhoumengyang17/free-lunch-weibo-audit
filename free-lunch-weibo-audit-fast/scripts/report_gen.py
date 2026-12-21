#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
免费午餐微博核查 · 提速版报告生成器（数据 JSON 进，定稿版式 HTML 出）
====================================================================
用法：
  python report_gen.py data.json --out 报告.html [--check]

版式与 2026-12-09 定稿报告一致（绿色头图 + 白卡片分节 + 一校一表 + 问题卡 +
证据图 + 脚注），CSS 内嵌，无外部依赖。--check 本地校验：标签闭合 + 本地
img/href 存在性，替代浏览器反复重载核对。

data.json 结构（所有文本字段均为 HTML 片段，可含 <b>/<a>/<span class>）：
{
 "title": "...", "header_h1": "...", "header_meta": "...",
 "meta_grid": ["<b>学校：</b>...", ...],
 "sections": [
   {"h": "一、核查结论速览", "blocks": [
     {"type":"verdict","cards":[{"cls":"v-ok","n":"10 条","l":"..."}]},
     {"type":"schoolbar","items":["<b>校名</b>","UID ..."]},
     {"type":"table","head":["日期","公示",...],"rows":[["11/16",{"html":"...","cls":"num"},...]],
      "colwidths":[58,76,...]},          // colwidths 可选，单位 px
     {"type":"p","html":"..."},
     {"type":"h3","html":"4.1 ..."},
     {"type":"foot","html":"..."},
     {"type":"ul","items":["..."]},
     {"type":"issue","cls":"i-b","badge":"b-b","badge_text":"B 档",
      "title":"B-1 ...","paras":["..."],"quote":"上报文案（未发送）：...",
      "img":"证据图.jpg","cap":"左：...；右：..."},
     {"type":"img","src":"xx.jpg","cap":"..."}
   ]}
 ]
}
"""
import argparse
import json
import os
import sys
from html.parser import HTMLParser

CSS = """
  :root{
    --ink:#1d232b; --sub:#5c6672; --line:#e3e6ea; --bg:#f4f6f8;
    --green:#3a9d4a; --green-bg:#eaf6ec; --red:#c0392b; --red-bg:#fdf0ee;
    --amber:#c47f17; --amber-bg:#fdf6e6; --blue:#2f6fb0; --blue-bg:#eaf2fb;
    --purple:#8e44ad; --purple-bg:#f8effa;
  }
  *{box-sizing:border-box;}
  body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.62 "Microsoft YaHei",system-ui,-apple-system,"Segoe UI",sans-serif;}
  .wrap{max-width:1180px;margin:24px auto 48px;padding:0 16px;}
  header.top{background:linear-gradient(135deg,#2f8f43,#4faf63);color:#fff;border-radius:16px;padding:22px 26px;margin-bottom:18px;}
  header.top h1{margin:0 0 6px;font-size:23px;letter-spacing:.4px;}
  .meta{font-size:13px;opacity:.95;}
  .meta-grid{display:flex;flex-wrap:wrap;gap:6px 26px;margin-top:10px;font-size:13px;}
  section{background:#fff;border-radius:14px;padding:20px 24px;margin-bottom:18px;box-shadow:0 1px 2px rgba(20,30,40,.05);}
  h2{font-size:18px;margin:0 0 12px;padding-left:11px;border-left:4px solid var(--green);line-height:1.25;}
  h3{font-size:15px;margin:18px 0 8px;color:#2d3640;}
  .sub{color:var(--sub);font-size:13px;}
  .verdict{display:flex;flex-wrap:wrap;gap:10px;margin:8px 0 6px;}
  .vcard{flex:1 1 190px;border-radius:12px;padding:12px 14px;border:1px solid var(--line);}
  .vcard .n{font-size:23px;font-weight:700;line-height:1.1;}
  .vcard .l{font-size:12.5px;color:var(--sub);margin-top:3px;}
  .v-ok{background:var(--green-bg);border-color:#bfe3c6;} .v-ok .n{color:var(--green);}
  .v-a{background:var(--red-bg);border-color:#efc9c4;} .v-a .n{color:var(--red);}
  .v-b{background:var(--purple-bg);border-color:#e2c8ea;} .v-b .n{color:var(--purple);}
  .v-c{background:#f3f4f6;border-color:#dfe2e7;} .v-c .n{color:#6b7480;}
  .v-w{background:var(--amber-bg);border-color:#eedfbf;} .v-w .n{color:var(--amber);}
  .schoolbar{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:center;background:#f7f9fa;border:1px solid var(--line);border-radius:10px;padding:9px 12px;font-size:13px;margin:6px 0 10px;}
  .schoolbar b{font-size:14px;}
  .ok{color:var(--green);font-weight:600;} .bad{color:var(--red);font-weight:600;} .warn{color:var(--amber);font-weight:600;} .note{color:var(--purple);font-weight:600;}
  table{width:100%;border-collapse:collapse;margin:8px 0 6px;font-size:12.8px;}
  th,td{border:1px solid var(--line);padding:7px 8px;vertical-align:top;text-align:left;}
  th{background:#f2f4f6;font-weight:600;font-size:12.5px;color:#3a444f;}
  td.day{font-weight:700;text-align:center;vertical-align:middle;background:#fafbfc;}
  td.num{text-align:right;font-variant-numeric:tabular-nums;}
  td.type-in{color:var(--blue);font-weight:600;white-space:nowrap;}
  td.type-out{color:var(--green);font-weight:600;white-space:nowrap;}
  tr:hover td{background:#fbfcfd;}
  .foot{margin:10px 0 0;font-size:13px;color:#333b45;background:#f8f9fa;border-left:3px solid #cfd6de;padding:8px 12px;border-radius:0 6px 6px 0;}
  .issue{border-radius:12px;padding:12px 14px;margin:12px 0;border:1px solid var(--line);}
  .issue.i-a{border-left:5px solid var(--red);background:var(--red-bg);}
  .issue.i-b{border-left:5px solid var(--purple);background:var(--purple-bg);}
  .issue.i-ok{border-left:5px solid var(--green);background:var(--green-bg);}
  .issue .t{font-weight:700;font-size:14.5px;margin-bottom:6px;}
  .badge{display:inline-block;color:#fff;font-size:11.5px;border-radius:999px;padding:2px 9px;margin-right:8px;vertical-align:1px;}
  .b-a{background:var(--red);} .b-b{background:var(--purple);} .b-c{background:#9aa3ad;} .b-ok{background:var(--green);}
  .issue p{margin:6px 0;font-size:13px;}
  .quote{background:#fff;border:1px dashed #b9c2cc;border-radius:8px;padding:8px 10px;font-size:12.8px;color:#333;}
  .evimg{margin-top:10px;}
  .evimg img{width:100%;height:auto;border-radius:9px;border:1px solid var(--line);display:block;}
  .evimg .cap{font-size:12px;color:var(--sub);margin-top:5px;}
  ul{margin:6px 0 4px;padding-left:20px;} li{margin:4px 0;font-size:13px;}
  a{color:var(--blue);text-decoration:none;} a:hover{text-decoration:underline;}
  .small{font-size:12.5px;}
  @media print{ body{background:#fff;} .wrap{max-width:100%;padding:0;} section,header.top{break-inside:avoid;} }
"""

VOID = {"meta", "br", "img", "hr", "input", "link", "col"}


def cell(c, tag="td"):
    if isinstance(c, dict):
        cls = f' class="{c["cls"]}"' if c.get("cls") else ""
        span = f' rowspan="{c["rowspan"]}"' if c.get("rowspan") else ""
        return f"<{tag}{cls}{span}>{c.get('html','')}</{tag}>"
    return f"<{tag}>{c}</{tag}>"


def evimg(src, cap):
    h = f'<div class="evimg"><img src="{src}" alt="证据图">'
    if cap:
        h += f'<div class="cap">{cap}</div>'
    return h + "</div>"


def block(b):
    t = b["type"]
    if t == "verdict":
        cards = "".join(f'<div class="vcard {c["cls"]}"><div class="n">{c["n"]}</div>'
                        f'<div class="l">{c["l"]}</div></div>' for c in b["cards"])
        return f'<div class="verdict">{cards}</div>'
    if t == "schoolbar":
        return '<div class="schoolbar">' + "".join(f"<span>{i}</span>" for i in b["items"]) + "</div>"
    if t == "table":
        h = "<table>"
        if b.get("colwidths"):
            h += "<colgroup>" + "".join(f'<col style="width:{w}px">' for w in b["colwidths"]) + "</colgroup>"
        if b.get("head"):
            h += "<tr>" + "".join(cell(x, "th") for x in b["head"]) + "</tr>"
        for r in b["rows"]:
            h += "<tr>" + "".join(cell(x) for x in r) + "</tr>"
        return h + "</table>"
    if t == "p":
        return f'<p>{b["html"]}</p>'
    if t == "h3":
        return f'<h3>{b["html"]}</h3>'
    if t == "foot":
        return f'<p class="foot">{b["html"]}</p>'
    if t == "ul":
        return "<ul>" + "".join(f"<li>{i}</li>" for i in b["items"]) + "</ul>"
    if t == "img":
        return evimg(b["src"], b.get("cap"))
    if t == "issue":
        h = f'<div class="issue {b.get("cls","i-a")}">'
        h += f'<div class="t"><span class="badge {b.get("badge","b-a")}">{b.get("badge_text","")}</span>{b["title"]}</div>'
        for p in b.get("paras", []):
            h += f"<p>{p}</p>"
        if b.get("quote"):
            h += f'<div class="quote">{b["quote"]}</div>'
        if b.get("img"):
            h += evimg(b["img"], b.get("cap"))
        return h + "</div>"
    raise ValueError(f"未知 block 类型: {t}")


def render(data):
    h = ['<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         f'<title>{data["title"]}</title>\n<style>{CSS}</style>\n</head>\n<body>\n<div class="wrap">',
         '<header class="top">',
         f'<h1>{data["header_h1"]}</h1>',
         f'<div class="meta">{data["header_meta"]}</div>',
         '<div class="meta-grid">' + "".join(f"<span>{m}</span>" for m in data.get("meta_grid", [])) + "</div>",
         "</header>"]
    for s in data["sections"]:
        h.append("<section>")
        h.append(f'<h2>{s["h"]}</h2>')
        for b in s.get("blocks", []):
            h.append(block(b))
        h.append("</section>")
    h.append("</div>\n</body>\n</html>")
    return "\n".join(h)


class Checker(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errors, self.refs = [], [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)
        d = dict(attrs)
        if tag == "img" and d.get("src"):
            self.refs.append(d["src"])
        if tag == "a" and d.get("href"):
            self.refs.append(d["href"])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"标签闭合异常 </{tag}>，栈顶 {self.stack[-1] if self.stack else '空'}")
        else:
            self.stack.pop()


def check(html, base):
    c = Checker()
    c.feed(html)
    if c.stack:
        c.errors.append(f"未闭合标签: {c.stack}")
    missing = []
    for r in c.refs:
        if r.startswith(("http", "#", "mailto:")):
            continue
        p = r.replace("file:///", "")
        p = p if os.path.isabs(p) else os.path.join(base, p)
        if not os.path.exists(p):
            missing.append(r)
    for m in missing:
        c.errors.append(f"本地引用缺失: {m}")
    return c.errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    data = json.load(open(a.data, encoding="utf-8"))
    html = render(data)
    open(a.out, "w", encoding="utf-8").write(html)
    print(f"报告已生成 {a.out}（{len(html.encode('utf-8'))} 字节，{len(data['sections'])} 节）")
    if a.check:
        errs = check(html, os.path.dirname(os.path.abspath(a.out)))
        if errs:
            for e in errs:
                print("  ✗", e, file=sys.stderr)
            sys.exit(3)
        print("本地校验通过：标签闭合、本地引用齐全。")


if __name__ == "__main__":
    main()
