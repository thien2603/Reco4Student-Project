# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # Try searching via homepage quick search
    page.goto("https://5giay.vn/search/?q=s%C3%A1ch&order=date&t=post", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    # Look for search form and check if there's a way to submit
    
    # Alternative: try XenForo search URL with "search" action 
    # Looking at the search form, action="search/search"
    page.goto("https://www.5giay.vn/search/search", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    html = page.content()
    print(f"search/search page title: {soup.title.get_text(strip=True) if soup.title else 'N/A'}")

    # Try the search using POST via JavaScript
    # Fill and submit
    input_el = page.locator("#ctrl_keywords")
    if input_el.count() > 0:
        input_el.fill("sách")
        page.wait_for_timeout(300)
        # Try pressing Tab then Enter
        page.keyboard.press("Tab")
        page.wait_for_timeout(200)
        page.keyboard.press("Enter")
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")
        items = soup.select("li.discussionListItem")
        links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
        print(f"search sách via Enter: items={len(items)}, links={len(links)}")
        if links:
            for h, t in [(a.get("href",""), a.get_text(strip=True)[:60]) for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15][:3]:
                print(f"  {t} -> {h}")

    # Try the search with full URL and additional params based on XenForo
    # XenForo search URL format: search/search?q=KEYWORD&t=post&o=date
    page.goto("https://5giay.vn/search/search?q=s%C3%A1ch+gi%C3%A1o+tr%C3%ACnh&t=post&o=date", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    items = soup.select("li.discussionListItem")
    links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
    print(f"search/search URL: items={len(items)}, links={len(links)}")

    # Also try no-www
    page.goto("https://5giay.vn/search/search?q=s%C3%A1ch+gi%C3%A1o+tr%C3%ACnh&t=post&o=date", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    items = soup.select("li.discussionListItem")
    links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
    print(f"search/search no-www: items={len(items)}, links={len(links)}")

    browser.close()
