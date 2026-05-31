# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    page.goto("https://www.5giay.vn/threads/do-dien-tu-vi-tinh-laptop.92/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")

    # Save HTML to analyze
    with open("5giay_debug.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Saved HTML to 5giay_debug.html")

    # List all elements with their classes
    print("\nAll elements with 'thread' or 'item' or 'listing' in class/id:")
    for el in soup.find_all(True):
        cls = el.get("class", [])
        id_ = el.get("id", "")
        name = el.name
        cls_str = " ".join(cls)
        id_str = id_
        combined = cls_str + " " + id_str
        if any(kw in combined.lower() for kw in ["thread", "item", "listing", "discussion", "struct", "node", "message", "advert"]):
            txt = el.get_text(strip=True)[:40]
            print(f"  <{name} id='{id_str}' class='{cls_str}'> {txt}")

    browser.close()
