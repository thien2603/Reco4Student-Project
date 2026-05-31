# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_default_timeout(45000)

    # Check laptop forum
    page.goto("https://www.nhattao.com/f/laptop-moi-cu.71/", wait_until="domcontentloaded")
    page.wait_for_timeout(8000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    title = soup.title.get_text(strip=True) if soup.title else "N/A"
    print(f"Title: {title}")
    
    is_error = bool(soup.find("div", class_="error_not_found"))
    print(f"Error: {is_error}")
    
    # Check for discussions
    items = soup.select("li.discussionListItem")
    print(f"discussionListItems: {len(items)}")
    
    # Check thread links
    thread_links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
    print(f"Thread links: {len(thread_links)}")
    
    # Look for any list items
    for sel in [".structItem", ".nodeList li", "li[class*='thread']", "li[class*='discussion']", "li[class*='item']"]:
        els = soup.select(sel)
        if els:
            print(f"  {sel}: {len(els)}")
    
    if items:
        for i, item in enumerate(items[:2]):
            print(f"\n--- Item {i} ---")
            print(f"  class: {item.get('class')}")
            title_link = item.select_one("a.title, a.avatarN, h3 a")
            if title_link:
                print(f"  Title: {title_link.get_text(strip=True)[:60]}")
                print(f"  Href: {title_link.get('href','')}")
            for div in item.find_all("div"):
                cls = " ".join(div.get("class", []))
                txt = div.get_text(strip=True)[:80]
                if txt:
                    print(f"  <div.{cls}>: {txt}")
    
    browser.close()
