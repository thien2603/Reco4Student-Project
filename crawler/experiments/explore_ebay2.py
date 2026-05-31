# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

urls = [
    ("ebay laptop", "https://www.ebay.com/sch/i.html?_nkw=laptop&LH_ItemCondition=4&_sop=15&rt=nc"),
    ("ebay sach", "https://www.ebay.com/sch/i.html?_nkw=textbook&LH_ItemCondition=4&_sop=15"),
    ("ebay phu-kien", "https://www.ebay.com/sch/i.html?_nkw=laptop+accessories&LH_ItemCondition=4&_sop=15"),
    ("ebay ban-ghe", "https://www.ebay.com/sch/i.html?_nkw=desk+chair&LH_ItemCondition=4&_sop=15"),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_default_timeout(30000)

    for name, url in urls:
        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(8000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")

            # eBay uses ul.srp-results > li.s-item
            items = soup.select("li.s-item")
            print(f"\n=== {name} ===")
            print(f"  Items: {len(items)}")

            if items:
                for i, item in enumerate(items[:3]):
                    title_el = item.select_one(".s-item__title")
                    price_el = item.select_one(".s-item__price")
                    link_el = item.select_one("a.s-item__link")
                    print(f"  [{i+1}] title: {title_el.get_text(strip=True)[:60] if title_el else 'N/A'}")
                    print(f"       price: {price_el.get_text(strip=True)[:30] if price_el else 'N/A'}")
                    if link_el:
                        print(f"       href: {link_el.get('href', '')[:80]}")

        except Exception as e:
            print(f"\n  [ERROR] {name}: {e}")

    browser.close()
