# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # Visit a sub-category listing
    page.goto("https://muare.vn/posts/ha-noi/may-tinh-thiet-bi-van-phong.61", wait_until="domcontentloaded")
    page.wait_for_timeout(8000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    print("Title:", soup.title.get_text(strip=True) if soup.title else "N/A")
    
    # Save HTML for analysis
    with open("muare_listing.html", "w", encoding="utf-8") as f:
        f.write(html)
    
    # Find item-like elements
    for sel in [".item", ".product-item", ".post-item", "li[class]", ".list-view .item", ".grid-view .item",
               "a[class*='item']", "div[class*='item']", ".thread", "li[class*='post']", ".content-item"]:
        els = soup.select(sel)
        if els:
            print(f"  {sel}: {len(els)}")
            for el in els[:2]:
                print(f"    {el.get('class')}: {el.get_text(strip=True)[:60]}")
    
    # Long text links (likely item links)
    links = [a for a in soup.find_all("a", href=True) if len(a.get_text(strip=True)) > 25]
    print(f"Links > 25 chars: {len(links)}")
    for a in links[:3]:
        print(f"  {a.get_text(strip=True)[:60]} -> {a.get('href','')[:60]}")
    
    # Check for item ID patterns
    print("\nLooking for post/thread patterns:")
    for a in soup.find_all("a", href=True):
        href = a.get("href", "")
        txt = a.get_text(strip=True)
        if "/posts/" in href and len(txt) > 20:
            print(f"  {txt[:50]} -> {href}")
    
    browser.close()
