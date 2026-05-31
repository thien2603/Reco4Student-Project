# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

# Try eBay with different URL and user agent
urls = [
    ("ebay laptop", "https://www.ebay.com/sch/i.html?_nkw=used+laptop&LH_ItemCondition=4&_sop=15&_fcid=1"),
    ("ebay phone", "https://www.ebay.com/sch/i.html?_nkw=used+iphone&LH_ItemCondition=4&_sop=15"),
    ("nhattao laptop", "https://www.nhattao.com/f/laptop-moi-cu.71/"),
    ("nhattao phone", "https://www.nhattao.com/f/dien-thoai-di-dong.70/"),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    page = context.new_page()

    for name, url in urls:
        try:
            page.goto(url, timeout=30000, wait_until="domcontentloaded")
            page.wait_for_timeout(8000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")

            # Count listing items / product cards
            items = soup.find_all(["li", "div", "article"], class_=lambda c: c and any(
                x in (c if isinstance(c, str) else " ".join(c)).lower()
                for x in ["s-item", "listing", "card", "product", "thread"]
            ))
            h_tags = soup.find_all(["h2", "h3"])
            print(f"  [{len(items):3d} cards, {len(h_tags):3d} h-tags] {name}")
            if h_tags:
                for h in h_tags[:3]:
                    print(f"       eg: {h.get_text(strip=True)[:60]}")
        except Exception as e:
            print(f"  [ERROR] {name}: {e}")

    browser.close()
