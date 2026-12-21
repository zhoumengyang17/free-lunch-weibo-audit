#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
免费午餐微博核查 · 扫码登录脚本（兜底通道）
============================================
浏览器窗口不可用、或访客态只能拿第一页时用本脚本建立登录态：
  1. 打开微博手机版登录页，截取二维码 PNG；
  2. 把二维码图发给用户，请用户用微博 APP 扫码（不许自行输入账号密码）；
  3. 轮询登录状态，成功后把 cookies 存入 persistent profile 与 json，
     供 weibo_grab.py 复用。

用法：
  python weibo_login.py --qr <二维码输出路径.png> [--wait 450]

依赖：pip install playwright；本机装有 Edge。
"""
import argparse
import json
import os
import sys
import time

try:
    from playwright.sync_api import sync_playwright
except ModuleNotFoundError:  # 可选依赖：仅在扫码登录时需要
    sync_playwright = None

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
PROFILE = os.environ.get("WB_AUDIT_PROFILE", os.path.expanduser("~/.wb_audit_profile"))
COOKIES = os.environ.get("WB_AUDIT_COOKIES", os.path.expanduser("~/.wb_audit_cookies.json"))
SIGNIN = ("https://passport.weibo.com/sso/signin?entry=wapsso&source=wapssowb"
          "&url=https%3A%2F%2Fm.weibo.cn%2F")


def logged_in(ctx):
    """用 api/config 判登录态（返回 login/uid），不依赖任何具体学校账号。"""
    try:
        pg = ctx.new_page()
        pg.goto("https://m.weibo.cn/api/config", timeout=30000)
        time.sleep(1.0)
        body = pg.inner_text("body")
        pg.close()
        j = json.loads(body)
        return bool(j.get("login"))
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qr", required=True, help="二维码 PNG 输出路径")
    ap.add_argument("--wait", type=int, default=450, help="等待扫码秒数（默认 450）")
    a = ap.parse_args()
    if sync_playwright is None:
        ap.error("缺少可选依赖 playwright；请先运行: python -m pip install -r requirements.txt")
    os.makedirs(os.path.dirname(os.path.abspath(a.qr)), exist_ok=True)
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            PROFILE, channel="msedge", headless=True, user_agent=UA, locale="zh-CN",
            viewport={"width": 900, "height": 800}, device_scale_factor=3)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        # 已登录则直接导出 cookies
        if logged_in(ctx):
            json.dump(ctx.cookies(), open(COOKIES, "w", encoding="utf-8"), ensure_ascii=False)
            print("ALREADY_LOGGED_IN")
            ctx.close()
            return
        page.goto(SIGNIN, timeout=45000)
        time.sleep(5)
        try:
            page.locator("img[src*='qr.weibo.cn']").first.screenshot(path=a.qr)
        except Exception:
            page.screenshot(path=a.qr)
        print("QR_SAVED", a.qr, flush=True)
        ok = False
        deadline = time.time() + a.wait
        while time.time() < deadline:
            time.sleep(3)
            if logged_in(ctx):
                ok = True
                break
        if ok:
            json.dump(ctx.cookies(), open(COOKIES, "w", encoding="utf-8"), ensure_ascii=False)
            print("LOGIN_OK", flush=True)
        else:
            print("LOGIN_TIMEOUT", flush=True)
        ctx.close()
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
