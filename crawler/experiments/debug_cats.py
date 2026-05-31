# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

urls = [
    ("sach", "https://www.chotot.com/mua-ban-sach-giao-trinh-tp-ho-chi-minh"),
    ("ban-ghe", "https://www.chotot.com/mua-ban-ban-ghe-hoc-tap-tp-ho-chi-minh"),
    ("phu-kien", "https://www.chotot.com/mua-ban-phu-kien-laptop-tp-ho-chi-minh"),
    ("do-gia-dung", "https://www.chotot.com/mua-ban-do-gia-dung-tp-ho-chi-minh"),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    for name, url in urls:
        print(f"\n=== {name} ===")
        page.goto(url, timeout=60000)
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_timeout(8000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        cards = soup.select("a.cwv3xk0")
        h2s = soup.find_all("h2")
        print(f"  URL: {page.url}")
        print(f"  Cards: {len(cards)}, h2s: {len(h2s)}")
        if h2s:
            for h2 in h2s[:3]:
                print(f"    - {h2.get_text(strip=True)[:60]}")

    browser.close()
