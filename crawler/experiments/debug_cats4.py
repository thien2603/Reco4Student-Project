# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import re

# Try broader categories and search URLs
urls = [
    ("do-gia-dung", "https://www.chotot.com/mua-ban-do-gia-dung-noi-that-tp-ho-chi-minh"),
    ("phu-kien", "https://www.chotot.com/mua-ban-phu-kien-dien-thoai-tp-ho-chi-minh"),
    ("search-sach", "https://www.chotot.com/mua-ban?q=s%C3%A1ch+gi%C3%A1o+tr%C3%ACnh"),
    ("search-ban-ghe", "https://www.chotot.com/mua-ban?q=b%C3%A0n+gh%E1%BA%BF+h%E1%BB%8Dc+t%E1%BA%ADp"),
    ("search-phu-kien", "https://www.chotot.com/mua-ban?q=ph%E1%BB%A5+ki%E1%BB%87n+laptop"),
    ("do-dien-tu", "https://www.chotot.com/mua-ban-do-dien-tu-tp-ho-chi-minh"),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_default_timeout(30000)

    for name, url in urls:
        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(8000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")
            cards = soup.select("a.cwv3xk0")
            h2s = soup.find_all("h2")
            print(f"  [{len(cards):3d} cards] {name}: {url[:70]}")
            if h2s:
                print(f"         eg: {h2s[0].get_text(strip=True)[:50]}")
        except Exception as e:
            print(f"  [ERR] {name}: {e}")

    browser.close()
