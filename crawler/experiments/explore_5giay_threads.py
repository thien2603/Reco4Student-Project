# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    urls = [
        ("laptop-phu-kien", "https://5giay.vn/laptop-phu-kien/"),
        ("computer", "https://5giay.vn/forums/computer-may-tinh-ban.14/"),
        ("dien-thoai", "https://5giay.vn/categories/dien-thoai.153/"),
    ]

    for name, url in urls:
        print(f"\n=== {name} ===")
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        is_error = bool(soup.find("div", class_="error_not_found"))
        print(f"  Error: {is_error}")
        print(f"  Title: {soup.title.get_text(strip=True)[:60] if soup.title else 'N/A'}")

        if not is_error:
            # Count thread links
            thread_links = []
            for a in soup.find_all("a", href=True):
                href = a.get("href", "")
                text = a.get_text(strip=True)
                if "/threads/" in href and text and len(text) > 15:
                    thread_links.append((href, text))

            print(f"  Thread links: {len(thread_links)}")
            if thread_links:
                for href, text in thread_links[:3]:
                    print(f"    {text[:50]}")
                    print(f"      -> {href}")

            # Check structure classes
            for sel in [".discussionList", "ol.discussionList", "li.discussionListItem", 
                       ".structItem", ".nodeList", ".mainContent li"]:
                els = soup.select(sel)
                if els:
                    print(f"  {sel}: {len(els)}")

    browser.close()
