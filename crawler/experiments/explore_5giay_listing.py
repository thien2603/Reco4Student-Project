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
    for i, item in enumerate(items[:3]):
        print(f"--- Item {i} ---")
        # Title link
        title_link = item.select_one("a.avatarN")
        href = title_link.get("href","") if title_link else ""
        title = title_link.get("title", "") if title_link else ""
        img = title_link.select_one("img") if title_link else None
        img_src = img.get("src","") if img else ""
        print(f"  Title: {title[:70]}")
        print(f"  Href: {href}")
        print(f"  Thumb: {img_src[:70]}")

        # All child divs
        for div in item.find_all("div", class_=True, recursive=False):
            cls = " ".join(div.get("class", []))
            txt = div.get_text(strip=True)[:150]
            print(f"  <div.{cls}>: {txt}")

            # Sub-elements in main
            if "main" in cls:
                for sub in div.find_all(True, recursive=False):
                    scls = " ".join(sub.get("class", []))
                    stxt = sub.get_text(strip=True)[:100]
                    stag = sub.name
                    print(f"    <{stag}.{scls}>: {stxt}")

    # Search for price in listing page
    print("\n--- Searching for price indicators ---")
    for text in ["price", "giá", "price", "money", "currency", "đồng", "vnđ", "k ", "triệu"]:
        els = soup.find_all(text=lambda t: t and text.lower() in t.lower()[:10])
        # limit to 3 matches
        count = 0
        for el in els:
            if count >= 3: break
            parent = el.parent
            pcls = " ".join(parent.get("class", [])) if hasattr(parent, "get") else ""
            print(f"  '{text}' in <{parent.name}.{pcls}>: {el.strip()[:60]}")
            count += 1

    browser.close()
