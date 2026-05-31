# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

urls = [
    ("olx laptop", "https://www.olx.com/singapore/items/q-laptop/?isSearchForm=1"),
    ("olx phone", "https://www.olx.com/singapore/items/q-iphone/?isSearchForm=1"),
    ("olx.vn redirect check", "https://olx.vn"),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    for name, url in urls:
        try:
            page.goto(url, timeout=30000, wait_until="domcontentloaded")
            page.wait_for_timeout(8000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")
            links = soup.find_all("a", href=True)
            text_links = [a for a in links if a.get_text(strip=True) and len(a.get_text(strip=True)) > 15]
            print(f"  [{len(text_links):4d}] {name} (final URL: {page.url[:70]})")
            # Look for listing cards
            cards = soup.select("li[data-cy='ad-card'], .css-1apmciz, [data-testid='listing-card']")
            print(f"       cards: {len(cards)}")
        except Exception as e:
            print(f"  [ERR] {name}: {e}")

    browser.close()
