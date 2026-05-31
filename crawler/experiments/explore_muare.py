# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    page.goto("https://muare.vn/laptop-cu", wait_until="domcontentloaded")
    page.wait_for_timeout(8000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    print("Title:", soup.title.get_text(strip=True) if soup.title else "N/A")
    
    # Find items
    # Common patterns
    for sel in [".product-item", ".item", "li[class*='product']", ".product", ".listing", ".ad-item", "a[class*='product']", ".main-item"]:
        els = soup.select(sel)
        if els:
            print(f"  {sel}: {len(els)}")
    
    # Find links with more than 20 char text
    links = [a for a in soup.find_all("a", href=True) if len(a.get_text(strip=True)) > 20]
    print(f"Links > 20 chars: {len(links)}")
    for a in links[:5]:
        print(f"  {a.get_text(strip=True)[:50]} -> {a.get('href','')[:60]}")
    
    # Save HTML
    with open("muare.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("\nSaved to muare.html")
    
    browser.close()
