# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    
    page.goto("https://5giay.vn/categories/dien-thoai.153/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    # Find all node/forum elements
    nodes = soup.select("ol.nodeList li.node, ol.nodeList li.forum")
    print(f"Node items: {len(nodes)}")
    
    # Also look for any ol.nodeList
    for ol in soup.select("ol.nodeList"):
        print(f"\nFound ol.nodeList:")
        for li in ol.find_all("li"):
            cls = " ".join(li.get("class", []))
            txt = li.get_text(strip=True)[:100]
            print(f"  <li.{cls}>: {txt}")
            # Find links in this li
            for a in li.find_all("a", href=True):
                h = a.get("href","")
                t = a.get_text(strip=True)
                if t and len(t) > 5:
                    print(f"    -> {t} ({h})")
    
    # Save HTML for reference
    with open("5giay_phone_cat.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("\nSaved to 5giay_phone_cat.html")
    
    # Also try quick search on homepage
    print("\n\nTrying quick search via homepage...")
    page.goto("https://5giay.vn", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    
    # Use the quick search input
    quick_search = page.locator("#QuickSearchQuery")
    if quick_search.count() > 0:
        quick_search.fill("điện thoại")
        page.wait_for_timeout(1000)
        page.keyboard.press("Enter")
        page.wait_for_timeout(5000)
        html3 = page.content()
        soup3 = BeautifulSoup(html3, "lxml")
        items = soup3.select("li.discussionListItem")
        links = [a for a in soup3.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
        print(f"Search results: {len(items)} items, {len(links)} thread links")
    else:
        print("Quick search not found")
    
    browser.close()
