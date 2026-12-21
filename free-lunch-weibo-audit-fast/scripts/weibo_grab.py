#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
免费午餐微博核查 · 全量采集脚本（兜底通道）
============================================
浏览器 plane 可用时优先在浏览器页面内 fetch（逻辑相同）；本脚本用于浏览器窗口
不可用时的兜底：playwright + 本机 Edge（channel="msedge"），persistent profile
保存登录态。

铁律（见 SKILL.md《采集完整性铁律》）：
  * 逐页翻页直到覆盖窗口（--from 指定窗口起点），不许只取第一页；
  * 不过滤卡片类型：纯文字/视频/转发/更正/收入博全收；
  * isLongText 取全文；转发记原博；
  * 输出 weibo_<uid>.json 清单 + 完整性元数据；
  * **完整性硬门禁**：未登录 / 翻页被打断 / 未翻到窗口起点之前 / 达到页数上限仍未覆盖
    → 清单标 "_INCOMPLETE": true 并以退出码 3 结束，禁止据此交付"已全量核查"。

用法：
  python weibo_grab.py <uid[,uid2,...]> --from YYYY-MM-DD [--pages N] [--out DIR]

依赖：pip install playwright；本机装有 Edge。登录态由 weibo_login.py 扫码建立。
直连 m.weibo.cn API（requests/PowerShell）一律 HTTP 432，是已验证死路，勿试。
"""
import argparse
import json
import os
import re
import sys
import time
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright
except ModuleNotFoundError:  # 可选依赖：仅在兜底采集时需要
    sync_playwright = None

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
PROFILE = os.environ.get("WB_AUDIT_PROFILE", os.path.expanduser("~/.wb_audit_profile"))
COOKIES = os.environ.get("WB_AUDIT_COOKIES", os.path.expanduser("~/.wb_audit_cookies.json"))

MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}


def clean(html):
    html = re.sub(r"<br\s*/?>", "\n", html or "")
    html = re.sub(r"<[^>]+>", "", html)
    return html.replace("&nbsp;", " ").strip()


def parse_at(s):
    """m.weibo.cn created_at：'Wed Dec 02 13:19:00 +0800 2026' / '2026-12-02' / '12-02'。
    相对格式（昨天/N小时前）返回 None。短 'MM-DD' 取不晚于今天的年份（跨年守卫）。"""
    if not s:
        return None
    m = re.match(r"\w{3} (\w{3}) (\d{2}) [\d:]+ \+\d{4} (\d{4})", s)
    if m and m.group(1) in MONTHS:
        return datetime(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.match(r"(\d{2})-(\d{2})$", s.strip())
    if m:
        now = datetime.now()
        cand = datetime(now.year, int(m.group(1)), int(m.group(2)))
        if cand > now:
            cand = datetime(now.year - 1, int(m.group(1)), int(m.group(2)))
        return cand
    return None


def fetch_json(page, url, tries=3):
    for k in range(tries):
        try:
            return page.evaluate(
                """async (u) => await fetch(u, {credentials:'include'}).then(r => r.json())""",
                url)
        except Exception:
            time.sleep(2 + 2 * k)
    return {"ok": -999}


def is_logged_in(page):
    j = fetch_json(page, "https://m.weibo.cn/api/config", tries=2)
    return bool(j and j.get("login"))


def full_text(page, mid):
    j = fetch_json(page, f"https://m.weibo.cn/api/statuses/show?id={mid}", tries=2)
    if j and j.get("text"):
        return clean(j["text"])
    return None


def grab(uid, max_pages, win_from, outdir):
    rows = []
    meta = {"uid": uid, "logged_in": False, "pages_fetched": 0, "total_reported": None,
            "reached_before_window": False, "reached_end_of_feed": False,
            "stopped_reason": None, "window_from": win_from.strftime("%Y-%m-%d") if win_from else None}
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE, channel="msedge", headless=True, user_agent=UA, locale="zh-CN")
        if os.path.exists(COOKIES):
            try:
                ctx.add_cookies(json.load(open(COOKIES, encoding="utf-8")))
            except Exception:
                pass
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(f"https://m.weibo.cn/u/{uid}", timeout=45000)
        time.sleep(4)
        meta["logged_in"] = is_logged_in(page)
        if not meta["logged_in"]:
            print(f"[{uid}] 未登录（访客态）——只能拿第一页，完整性门禁不通过。请先运行 weibo_login.py。",
                  file=sys.stderr)
        since = None
        for pg in range(1, max_pages + 1):
            url = (f"https://m.weibo.cn/api/container/getIndex?type=uid&value={uid}"
                   f"&containerid=107603{uid}&page={pg}")
            if since:
                url += f"&since_id={since}"
            j = fetch_json(page, url)
            # page=N 失败时退回 since_id 分页
            if (not j or j.get("ok") != 1) and since:
                j = fetch_json(page, f"https://m.weibo.cn/api/container/getIndex?containerid=107603{uid}&since_id={since}")
            if not j or j.get("ok") != 1:
                meta["stopped_reason"] = "login_wall" if not meta["logged_in"] else "fetch_failed"
                print(f"[{uid}] page{pg} 停止 ok={j.get('ok') if j else None}", file=sys.stderr)
                break
            meta["pages_fetched"] = pg
            data = j.get("data") or {}
            if meta["total_reported"] is None:
                meta["total_reported"] = (data.get("cardlistInfo") or {}).get("total")
            cards = data.get("cards", [])
            if not cards:
                meta["reached_end_of_feed"] = True
                meta["stopped_reason"] = "end_of_feed"
                break
            for c in cards:
                m = c.get("mblog")
                if not m:
                    rows.append({"pg": pg, "card_type": c.get("card_type"), "no_mblog": True,
                                 "desc": c.get("desc") or "", "mid": None, "at": None,
                                 "text": "", "pics": []})
                    continue
                rt = m.get("retweeted_status")
                text = clean(m.get("text"))
                if m.get("isLongText"):
                    ft = full_text(page, m.get("id"))
                    if ft:
                        text = ft
                rows.append({
                    "pg": pg, "card_type": c.get("card_type"),
                    "mid": m.get("id"), "bid": m.get("bid"), "at": m.get("created_at"),
                    "text": text, "pics": m.get("pic_ids") or [], "pic_num": m.get("pic_num"),
                    "isLongText": m.get("isLongText"),
                    "rt_mid": rt.get("id") if rt else None,
                    "rt_text": clean(rt.get("text")) if rt else None,
                    "rt_pics": (rt.get("pic_ids") or []) if rt else [],
                    "page_info": (m.get("page_info") or {}).get("type"),
                })
            last = cards[-1].get("mblog") or {}
            since = last.get("id") or since
            last_at = parse_at(last.get("created_at"))
            print(f"[{uid}] page{pg}: cards={len(cards)} last={last.get('created_at')}")
            if win_from and last_at and last_at < win_from:
                meta["reached_before_window"] = True
                meta["stopped_reason"] = "before_window"
                break
            time.sleep(2)
        else:
            meta["stopped_reason"] = "max_pages"
        try:
            json.dump(ctx.cookies(), open(COOKIES, "w", encoding="utf-8"), ensure_ascii=False)
        except Exception:
            pass
        ctx.close()

    mblogs = [r for r in rows if r.get("mid")]
    meta["mblog_count"] = len(mblogs)
    meta["card_count"] = len(rows)
    # 完整性判定：必须登录，且（翻到窗口起点之前 或 已到账号底部）
    complete = meta["logged_in"] and (meta["reached_before_window"] or meta["reached_end_of_feed"])
    meta["_INCOMPLETE"] = not complete
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, f"weibo_{uid}.json")
    json.dump({"meta": meta, "rows": rows}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"[{uid}] 卡片 {len(rows)} / 微博 {len(mblogs)} -> {out}")
    print(f"[{uid}] 完整性: {'通过' if complete else '不通过 _INCOMPLETE'} | {json.dumps(meta, ensure_ascii=False)}")
    return complete


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("uids", help="微博 uid，逗号分隔")
    ap.add_argument("--from", dest="win_from", help="窗口起点 YYYY-MM-DD，翻到早于该日期为止")
    ap.add_argument("--pages", type=int, default=15, help="最大翻页数（默认 15）")
    ap.add_argument("--out", default=".", help="清单输出目录")
    a = ap.parse_args()
    if sync_playwright is None:
        ap.error("缺少可选依赖 playwright；请先运行: python -m pip install -r requirements.txt")
    try:
        win_from = datetime.strptime(a.win_from, "%Y-%m-%d") if a.win_from else None
    except ValueError:
        ap.error("--from 需要 YYYY-MM-DD 格式的日期")
    all_ok = True
    for uid in a.uids.split(","):
        ok = grab(uid.strip(), a.pages, win_from, a.out)
        all_ok = all_ok and ok
    sys.exit(0 if all_ok else 3)


if __name__ == "__main__":
    main()
