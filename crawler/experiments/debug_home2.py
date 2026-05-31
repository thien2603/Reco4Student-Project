# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

# Try different URL patterns
urls_to_try = [
    "https://www.chotot.com/mua-ban-sach-tp-ho-chi-minh",
    "https://www.chotot.com/mua-ban-sach-giao-khoa-tp-ho-chi-minh",
    "https://www.chotot.com/mua-ban-ban-hoc-tp-ho-chi-minh",
    "https://www.chotot.com/mua-ban-phu-kien-dien-thoai-tp-ho-chi-minh",
    "https://www.chotot.com/mua-ban-do-dien-tu-tp-ho-chi-minh",
    "https://www.chotot.com/mua-ban-do-gia-dung-tp-ho-chi-minh",
    "https://www.chotot.com/mua-ban-tui-xach-tp-ho-chi-minh",
    "https://www.chotot.com/mua-ban-dong-ho-tp-ho-chi-minh",
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    for url in urls_to_try:
        page.goto(url, timeout=60000)
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")
        cards = soup.select("a.cwv3xk0")
        h2s = soup.find_all("h2")
        
        title_text = page.title()
        status = "OK" if cards else "EMPTY"
        preview = h2s[0].get_text(strip=True)[:50] if h2s else "N/A"
        print(f"  [{status}] {url}")
        print(f"           cards={len(cards)} h2s={len(h2s)} preview={preview}")

    browser.close()
