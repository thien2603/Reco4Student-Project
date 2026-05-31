# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    
    page.goto("https://5giay.vn/search/?q=%C4%91i%E1%BB%87n+tho%E1%BA%A1i&order=date&t=post", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    # Save for analysis
    with open("5giay_search.html", "w", encoding="utf-8") as f:
        f.write(html)
    
    # Find all result-like elements
    print("Title:", soup.title.get_text(strip=True) if soup.title else "N/A")
    
    # Find links with thread hrefs
    thread_links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
    print(f"Thread links: {len(thread_links)}")
    for a in thread_links[:5]:
        href = a.get("href","")
        txt = a.get_text(strip=True)[:60]
        print(f"  {txt} -> {href}")
    
    # Check search result structure
    print("\nResult-like elements:")
    for sel in ["li.searchResult", ".searchResult", ".result", "li[class*='result']", ".discussionListItem"]:
        els = soup.select(sel)
        print(f"  {sel}: {len(els)}")
    
    print("\nContent area:")
    content = soup.find("div", id="content")
    if content:
        # Remove scripts
        for script in content.find_all("script"):
            script.decompose()
        for div in content.find_all("div", class_="great-a-banner"):
            div.decompose()
        for div in content.find_all("div", class_="great-b-banner"):
            div.decompose()
        main_text = content.get_text(strip=True)[:500]
        print(f"  {main_text}")
        
        # Show first 5k of HTML for analysis
        with open("5giay_search_content.html", "w", encoding="utf-8") as f:
            f.write(str(content)[:10000])
        print("\nSaved content HTML")

    browser.close()
