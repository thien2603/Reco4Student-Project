# -*- coding: utf-8 -*-
import sys, io, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

# Test each site manually by loading the page and checking structure
sites = {
    "ebay": {
        "urls": {
            "laptop": "https://www.ebay.com/sch/i.html?_nkw=laptop&LH_ItemCondition=4&_sop=15",
            "phone":  "https://www.ebay.com/sch/i.html?_nkw=iphone&LH_ItemCondition=4&_sop=15",
        }
    },
    "5giay": {
        "urls": {
            "laptop": "https://www.5giay.vn/threads/do-dien-tu-vi-tinh-laptop.92/",
            "phone":  "https://www.5giay.vn/threads/dien-thoai.93/",
        }
    },
    "nhattao": {
        "urls": {
            "laptop": "https://www.nhattao.com/f/laptop-moi-cu.71/",
            "phone":  "https://www.nhattao.com/f/dien-thoai-di-dong.70/",
        }
    }
}

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_default_timeout(30000)

    for site_name, site_info in sites.items():
        print(f"\n=== {site_name} ===")
        for cat_name, url in site_info["urls"].items():
            try:
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_timeout(8000)
                html = page.content()
                soup = BeautifulSoup(html, "lxml")

                if site_name == "ebay":
                    cards = soup.select("li.s-item")
                    titles = [c.select_one(".s-item__title") for c in cards]
                    valid = sum(1 for t in titles if t and t.get_text(strip=True) and t.get_text(strip=True).lower() != "shop on ebay")
                    print(f"  {cat_name}: {valid} items")
                else:
                    cards = soup.select("li.discussionListItem, .discussionListItem")
                    # Also count any links with /threads/ in href
                    thread_links = [a for a in soup.find_all("a", href=True) if "/threads/" in a["href"] and len(a.get_text(strip=True)) > 15]
                    error = soup.find("div", class_="error_not_found")
                    print(f"  {cat_name}: cards={len(cards)} thread_links={len(thread_links)} error={'YES' if error else 'no'}")

            except Exception as e:
                print(f"  {cat_name}: ERROR {e}")

    browser.close()
