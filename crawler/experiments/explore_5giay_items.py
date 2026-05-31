# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    page.goto("https://5giay.vn/laptop-phu-kien/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")

    items = soup.select("li.discussionListItem")
    print(f"Total discussionListItems: {len(items)}")

    # Examine the first few items
    for i, item in enumerate(items[:5]):
        print(f"\n--- Item {i} ---")
        print(f"  class: {item.get('class')}")
        print(f"  inner HTML (first 500 chars): {str(item)[:500]}")

    # Also check for thread links with different format
    print("\n\nAll links containing 'thread':")
    for a in soup.find_all("a", href=True):
        href = a.get("href", "")
        text = a.get_text(strip=True)
        if "thread" in href.lower() and text and len(text) > 5:
            print(f"  {text[:60]:60s} {href}")

    browser.close()
