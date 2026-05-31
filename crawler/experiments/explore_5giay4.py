# -*- coding: utf-8 -*-
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        viewport={"width": 1920, "height": 1080},
    )
    page = context.new_page()

    # Visit homepage and find laptop category URL
    print("1. Visiting homepage...")
    page.goto("https://www.5giay.vn", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    # Find all links with text containing laptop
    print("\n2. Links with 'laptop' (case-insensitive):")
    for a in soup.find_all("a", href=True):
        text = a.get_text(strip=True)
        href = a.get("href", "")
        if "laptop" in text.lower() and len(href) > 5:
            print(f"   {text[:50]:50s} {href[:60]}")
    
    # Find category/forum links
    print("\n3. All category-like links:")
    for a in soup.find_all("a", href=True):
        href = a.get("href", "")
        text = a.get_text(strip=True)
        if "/forums/" in href or "/categories/" in href or "/f/" in href:
            print(f"   {text[:40]:40s} {href}")
    
    # Find node/category elements
    print("\n4. Node items:")
    for el in soup.select("[class*='node']"):
        name = el.name
        cls = " ".join(el.get("class", []))
        txt = el.get_text(strip=True)[:60]
        print(f"   <{name}> {cls[:60]:60s} {txt[:40]}")

    # Try a different URL pattern - the search page
    print("\n5. Trying search page...")
    page.goto("https://www.5giay.vn/search/?q=laptop&order=date&t=post", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    print(f"   Title: {page.title()}")
    html2 = page.content()
    soup2 = BeautifulSoup(html2, "lxml")
    is_error2 = bool(soup2.find("div", class_="error_not_found"))
    print(f"   Error: {is_error2}")
    if not is_error2:
        links = [a for a in soup2.find_all("a", href=True) if a.get_text(strip=True) and len(a.get_text(strip=True)) > 15]
        print(f"   Links with text: {len(links)}")

    browser.close()
