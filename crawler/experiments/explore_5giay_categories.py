# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    
    # Visit homepage and find all category/forum links
    page.goto("https://5giay.vn", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    # Find relevant category/forum links
    print("=== Category/Forum links ===")
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a.get("href", "")
        text = a.get_text(strip=True)
        if not text or len(text) < 5:
            continue
        if "/categories/" in href:
            if href not in seen:
                seen.add(href)
                print(f"  CAT: {text[:40]:40s} -> {href}")
        elif "/forums/" in href:
            if href not in seen:
                seen.add(href)
                print(f"  FRM: {text[:40]:40s} -> {href}")
    
    # Now visit specific category pages to find thread-listing forums
    target_categories = [
        ("dien-thoai", "https://5giay.vn/categories/dien-thoai.153/"),
        ("dien-may", "https://5giay.vn/categories/dien-may.154/"),
        ("laptop", "https://5giay.vn/categories/laptop-pc-tablet.3/"),
        ("thoi-trang", "https://5giay.vn/categories/thoi-trang.112/"),
    ]
    
    print("\n=== Exploring sub-forums ===")
    # From homepage, I got the sub-forum links:
    sub_forums = {
        "laptop": {"laptop-phu-kien": "https://5giay.vn/laptop-phu-kien/", 
                   "may-tinh-bang": "https://5giay.vn/forums/may-tinh-bang-va-phu-kien.145/",
                   "computer": "https://5giay.vn/forums/computer-may-tinh-ban.14/"},
        "phone": {"dien-thoai": "https://5giay.vn/categories/dien-thoai.153/"},
        "dien-may": {"dien-tu": "https://5giay.vn/categories/dien-may.154/"},
    }
    
    # Try to find phone sub-forums by visiting the phone category
    print("\nVisiting phone category to find phone sub-forum URL...")
    page.goto("https://5giay.vn/categories/dien-thoai.153/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html2 = page.content()
    soup2 = BeautifulSoup(html2, "lxml")
    
    # Find sub-forum links
    for a in soup2.find_all("a", href=True):
        href = a.get("href", "")
        text = a.get_text(strip=True)
        if "/forums/" in href and text and len(text) > 5:
            print(f"  FRM: {text[:40]:40s} -> {href}")
    
    # Also check the specific phone forum
    print("\nVisiting phone forum...")
    for url in ["https://5giay.vn/forums/dien-thoai.93/", "https://5giay.vn/forums/dien-thoai-di-dong.70/"]:
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html3 = page.content()
        soup3 = BeautifulSoup(html3, "lxml")
        is_error = bool(soup3.find("div", class_="error_not_found"))
        items = len(soup3.select("li.discussionListItem"))
        print(f"  {url}: error={is_error}, items={items}")
    
    browser.close()
