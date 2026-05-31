# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    
    page.goto("https://5giay.vn", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    # Find all sub-forum links (relative paths without / and not starting with /)
    forums = {}
    for a in soup.find_all("a", href=True):
        href = a.get("href", "")
        text = a.get_text(strip=True)
        if not text or "/" in href or href.startswith("http") or href.startswith("/") or href.startswith("javascript") or href.startswith("mailto"):
            continue
        if len(text) > 3 and len(href) > 3:
            forums[href] = text
    
    print("=== Sub-forum short URLs ===")
    for href, text in sorted(forums.items()):
        print(f"  {href:40s} -> {text}")
    
    # Also check specific categories that might be useful
    print("\n=== Checking relevant forums ===")
    targets = {
        "sach": ["https://5giay.vn/sach/", "https://5giay.vn/sach-giao-trinh/"],
        "ban-ghe": ["https://5giay.vn/ban-ghe/", "https://5giay.vn/ban/", "https://5giay.vv/noi-that/"],
        "do-gia-dung": ["https://5giay.vn/do-gia-dung/", "https://5giay.vn/dien-may/"],
        "phu-kien": ["https://5giay.vn/phu-kien/"],
    }
    
    for cat, urls in targets.items():
        for url in urls:
            try:
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_timeout(5000)
                html2 = page.content()
                soup2 = BeautifulSoup(html2, "lxml")
                is_error = bool(soup2.find("div", class_="error_not_found"))
                items = soup2.select("li.discussionListItem")
                title = soup2.title.get_text(strip=True)[:50] if soup2.title else "N/A"
                print(f"  {url:50s}: err={is_error}, items={len(items)}, {title}")
            except Exception as e:
                print(f"  {url:50s}: ERROR {str(e)[:40]}")
    
    # Check other categories for more forums
    print("\n=== Checking category pages for sub-forums ===")
    cats = [
        ("dien-may", "https://5giay.vn/categories/dien-may.154/"),
        ("thoi-trang", "https://5giay.vn/categories/thoi-trang.112/"),
        ("nha-dat-noi-that", "https://5giay.vn/categories/nha-dat-noi-that.155/"),
    ]
    for name, url in cats:
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html3 = page.content()
        soup3 = BeautifulSoup(html3, "lxml")
        print(f"\n{name} sub-forums:")
        for li in soup3.select("ol.nodeList li.node"):
            txt = li.get_text(strip=True)[:100]
            # Find forum links
            for a in li.find_all("a", href=True):
                h = a.get("href", "")
                t = a.get_text(strip=True)
                if t and len(t) > 3 and h and "/" not in h.rstrip("/") and not h.startswith("/"):
                    print(f"  {h:40s} -> {t[:40]}")

    browser.close()
