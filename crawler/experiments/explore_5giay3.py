# -*- coding: utf-8 -*-
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        viewport={"width": 1920, "height": 1080},
    )
    page = context.new_page()

    # First visit homepage
    print("1. Visiting homepage...")
    page.goto("https://www.5giay.vn", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    print(f"   Title: {page.title()}")
    
    # Now navigate to thread page
    print("2. Navigating to thread page...")
    page.goto("https://www.5giay.vn/threads/do-dien-tu-vi-tinh-laptop.92/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    print(f"   Title: {page.title()}")
    
    html = page.content()
    soup = BeautifulSoup(html, "lxml")

    # Check if error
    is_error = bool(soup.find("div", class_="error_not_found"))
    print(f"   Error: {is_error}")
    
    if not is_error:
        # Success! Explore structure
        print("\n3. Page structure:")
        for sel in ["li.discussionListItem", ".discussionList li", ".structItem", "li[class*='thread']", ".mainContent li"]:
            els = soup.select(sel)
            if els:
                print(f"   {sel}: {len(els)} items")
                for el in els[:2]:
                    txt = el.get_text(strip=True)[:80]
                    print(f"     {txt}")
        
        # Check all links
        links = soup.find_all("a", href=True)
        print(f"\n   Total links: {len(links)}")
        text_links = [(a.get("href",""), a.get_text(strip=True)) for a in links if a.get_text(strip=True) and len(a.get_text(strip=True)) > 15]
        print(f"   With text >15 chars: {len(text_links)}")
        for href, text in text_links[:5]:
            print(f"     {text[:60]} -> {href[:60]}")
    else:
        # Print page info for debugging
        print(f"   Page length: {len(html)}")
        print(f"   Has login: {'login' in html.lower()[:3000]}")
        # Find the error message
        error_div = soup.find("div", class_="error_not_found")
        if error_div:
            print(f"   Error div text: {error_div.get_text(strip=True)[:100]}")
        print(f"\n   HTML snippet around main content:")
        content = soup.find("div", id="content")
        if content:
            print(f"   content class: {content.get('class')}")
            print(f"   content inner: {content.get_text(strip=True)[:200]}")

    browser.close()
