# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # Explore 5giay.vn thread listing page
    page.goto("https://www.5giay.vn/threads/do-dien-tu-vi-tinh-laptop.92/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")

    # Print page title
    print("Title:", soup.title.get_text(strip=True) if soup.title else "N/A")
    print()

    # Explore structure
    # Check for discussion list
    for tag in ["li", "div", "table"]:
        els = soup.select(f"{tag}[class*='discussion']")
        if els:
            print(f"  {tag}[class*='discussion']: {len(els)}")
            for i, el in enumerate(els[:3]):
                print(f"    [{i}] class={el.get('class')}")

    # Check for thread list
    for tag in ["li", "div", "table"]:
        els = soup.select(f"{tag}[class*='thread']")
        if els:
            print(f"  {tag}[class*='thread']: {len(els)}")

    # Check for common XenForo classes
    for cls in ["discussionListItem", "structItem", "nodeList", "messageList"]:
        els = soup.select(f".{cls}")
        if els:
            print(f"  .{cls}: {len(els)}")

    # Find all title-like elements
    print("\nAll title elements:")
    for sel in ["a[class*='title']", "h3 a", "h2 a", "[class*='title'] a"]:
        els = soup.select(sel)
        for el in els[:5]:
            txt = el.get_text(strip=True)
            if txt and len(txt) > 15:
                print(f"  [{sel}] {txt[:60]}")

    # Check pagination
    pag = soup.select_one("div[class*='pagination'], nav[class*='pagination'], .pageNav")
    if pag:
        print(f"\nPagination: {pag.get_text(strip=True)[:100]}")
    else:
        print("\nNo pagination found")

    # Check links with /threads/ in href
    thread_links = []
    for a in soup.find_all("a", href=True):
        href = a.get("href", "")
        text = a.get_text(strip=True)
        if "/threads/" in href and len(text) > 15:
            thread_links.append((href, text))

    print(f"\nTotal thread links: {len(thread_links)}")
    for href, text in thread_links[:5]:
        print(f"  {text[:60]}")
        print(f"    {href}")

    # Check for price elements in the listing
    print("\nPrice-like elements:")
    for el in soup.find_all(attrs={"class": lambda c: c and any(x in str(c).lower() for x in ["price", "cost", "money", "currency"])}):
        print(f"  {el.name}[class={el.get('class')}]: {el.get_text(strip=True)[:50]}")

    browser.close()
