# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # Visit category page
    page.goto("https://5giay.vn/categories/laptop-pc-tablet.3/", wait_until="domcontentloaded")
    page.wait_for_timeout(8000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")

    print("Title:", soup.title.get_text(strip=True) if soup.title else "N/A")
    print()

    # Check if error
    is_error = bool(soup.find("div", class_="error_not_found"))
    print(f"Error: {is_error}")

    if is_error:
        print("Page is error_not_found")
        # Print what's in the content div
        content = soup.find("div", id="content")
        if content:
            print(f"Content: {content.get_text(strip=True)[:300]}")
    else:
        # Find thread links
        print("\nThread links (with /threads/):")
        threads = []
        for a in soup.find_all("a", href=True):
            href = a.get("href", "")
            text = a.get_text(strip=True)
            if "/threads/" in href and text and len(text) > 15 and "page-" not in href:
                threads.append((href, text))

        print(f"Total: {len(threads)}")
        if threads:
            for href, text in threads[:10]:
                print(f"  {text[:60]}")
                print(f"    -> {href}")

        # Show page structure
        print("\nPage elements:")
        for sel in ["li[class*='discussion']", ".discussionList", ".structItem", "ol[class*='discussion']"]:
            els = soup.select(sel)
            print(f"  {sel}: {len(els)}")

        # Save HTML for analysis
        with open("5giay_cat.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("\nSaved to 5giay_cat.html")

    browser.close()
