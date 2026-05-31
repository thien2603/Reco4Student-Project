# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # Try different search approach
    # Method 1: Go to search page and fill form
    page.goto("https://5giay.vn/search/", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    
    # Fill search input
    search_input = page.locator("input[name='keywords']")
    if search_input.count() > 0:
        search_input.fill("laptop")
        page.wait_for_timeout(1000)
        # Click search button
        search_btn = page.locator("input[type='submit'], button[type='submit']")
        if search_btn.count() > 0:
            search_btn.first.click()
            page.wait_for_timeout(5000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")
            links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
            items = soup.select("li.discussionListItem")
            print(f"After form submit: {len(items)} items, {len(links)} thread links")
        else:
            print("No submit button found")
    else:
        print("No search input found")
    
    # Method 2: Try different URL format
    urls = [
        "https://5giay.vn/search/search?q=laptop",
        "https://5giay.vn/search/member?user_id=0&content=thread&q=laptop",
        "https://5giay.vn/find-new/threads?q=laptop",
    ]
    for url in urls:
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")
        is_error = bool(soup.find("div", class_="error_not_found"))
        items = soup.select("li.discussionListItem")
        links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
        print(f"[{url[:60]}]: err={is_error}, items={len(items)}, links={len(links)}")

    browser.close()
