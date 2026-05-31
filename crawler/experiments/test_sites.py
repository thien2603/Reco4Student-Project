# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

sites = [
    ("ebay laptop cu", "https://www.ebay.com/sch/i.html?_nkr=1&_nkw=used+laptop+intel+i5&_sop=15&LH_ItemCondition=4&_fsrp=1"),
    ("5giay laptop", "https://www.5giay.vn/threads/do-dien-tu-vi-tinh-laptop.92/"),
    ("5giay dien-thoai", "https://www.5giay.vn/threads/dien-thoai-may-tinh-bang.93/"),
    ("craigslist laptop", "https://saigon.craigslist.org/search/sya?query=laptop"),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    for name, url in sites:
        try:
            page.goto(url, timeout=30000, wait_until="domcontentloaded")
            page.wait_for_timeout(6000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")
            # Count links containing typical listing patterns
            links = soup.find_all("a", href=True)
            title_count = sum(1 for a in links if a.get_text(strip=True) and len(a.get_text(strip=True)) > 15)
            print(f"  [{title_count:4d} links] {name}: {url[:70]}")
        except Exception as e:
            print(f"  [ERROR] {name}: {e}")

    browser.close()
