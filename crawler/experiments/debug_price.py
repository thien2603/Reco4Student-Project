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
    for i, item in enumerate(items[:2]):
        print(f"\n=== Item {i} ===")
        # Print raw HTML of listBlock main area
        main_block = item.select_one("div.listBlock.main")
        if main_block:
            print("Raw HTML around text:")
            # Print all child elements and text nodes
            for child in main_block.children:
                if child.name:
                    cls = " ".join(child.get("class", []))
                    txt = child.get_text(strip=True)[:80]
                    print(f"  <{child.name} class='{cls}'> {txt}")
                elif child.string and child.string.strip():
                    print(f"  [text] {child.string.strip()[:80]}")

            # Print the full HTML of listBlock.main for item 0
            if i == 0:
                print("\nFull HTML of listBlock.main:")
                print(str(main_block)[:500])

    browser.close()
