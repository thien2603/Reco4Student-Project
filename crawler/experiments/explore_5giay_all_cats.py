# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # Visit laptop-phu-kien again to check pagination
    page.goto("https://5giay.vn/laptop-phu-kien/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    # Check for pagination
    pagination = soup.select_one(".pageNav, .PageNav, nav[class*='page']")
    if pagination:
        print(f"Pagination: {pagination.get_text(strip=True)[:100]}")
        # Find page links
        page_links = pagination.find_all("a")
        for a in page_links:
            print(f"  {a.get('href', '')} -> {a.get_text(strip=True)}")
    else:
        print("No pagination found for laptop-phu-kien")
    
    # Also check if there's a "page-2" we can try
    page2_urls = [
        "https://5giay.vn/laptop-phu-kien/page-2",
        "https://5giay.vn/laptop-phu-kien/page/2",
        "https://5giay.vn/laptop-phu-kien/?page=2",
    ]
    for url in page2_urls:
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html2 = page.content()
        soup2 = BeautifulSoup(html2, "lxml")
        is_error = bool(soup2.find("div", class_="error_not_found"))
        items = soup2.select("li.discussionListItem")
        print(f"  {url}: err={is_error}, items={len(items)}")

    # Now test phone forum
    print("\nTesting phone forums:")
    for name, url in [
        ("mobile", "https://5giay.vn/mobile/"),
        ("iphone", "https://5giay.vn/iphone/"),
        ("phu-kien-dt", "https://5giay.vn/phu-kien-dien-thoai/"),
    ]:
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html3 = page.content()
        soup3 = BeautifulSoup(html3, "lxml")
        is_error = bool(soup3.find("div", class_="error_not_found"))
        items = soup3.select("li.discussionListItem")
        title = soup3.title.get_text(strip=True)[:50] if soup3.title else "N/A"
        print(f"  {name}: err={is_error}, items={len(items)}, title={title}")
    
    # Find more category forums from homepage
    page.goto("https://5giay.vn", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html4 = page.content()
    soup4 = BeautifulSoup(html4, "lxml")
    
    print("\nAll sub-forum URLs:")
    for a in soup4.find_all("a", href=True):
        href = a.get("href", "")
        # Only show relative paths that look like forums
        if href and not href.startswith("http") and not href.startswith("/") and "/" not in href.rstrip("/"):
            text = a.get_text(strip=True)
            if text:
                print(f"  {href:40s} -> {text[:40]}")

    browser.close()
