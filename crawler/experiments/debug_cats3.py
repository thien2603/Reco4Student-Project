# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

test_urls = [
    ("sach", "https://www.chotot.com/mua-ban-sach-giao-khoa-tp-ho-chi-minh"),
    ("ban-hoc", "https://www.chotot.com/mua-ban-ban-hoc-tp-ho-chi-minh"),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_default_timeout(30000)

    for name, url in test_urls:
        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(8000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")
            cards = soup.select("a.cwv3xk0")
            h2s = soup.find_all("h2")
            body_text = soup.body.get_text(strip=True) if soup.body else ""
            print(f"\n=== {name} ===")
            print(f"  URL: {page.url}")
            print(f"  Cards: {len(cards)}, h2s: {len(h2s)}")
            if h2s:
                for h2 in h2s[:3]:
                    print(f"    {h2.get_text(strip=True)[:60]}")
            else:
                print(f"  Body preview: {body_text[:200]}")
        except Exception as e:
            print(f"  Error: {e}")

    browser.close()
