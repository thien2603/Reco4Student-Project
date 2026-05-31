# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import requests
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

urls = [
    ("ebay laptop", "https://www.ebay.com/sch/i.html?_nkw=laptop&LH_ItemCondition=4&_sop=15&rt=nc"),
    ("ebay phone", "https://www.ebay.com/sch/i.html?_nkw=iphone&LH_ItemCondition=4&_sop=15&rt=nc"),
    ("ebay sach", "https://www.ebay.com/sch/i.html?_nkw=textbook&LH_ItemCondition=4&_sop=15"),
    ("amazon laptop", "https://www.amazon.com/s?k=used+laptop&rh=p_36%3A-100000&ref=sr_st_date-desc-rank&s=date-desc-rank"),
]

for name, url in urls:
    try:
        resp = requests.get(url, headers=headers, timeout=30)
        soup = BeautifulSoup(resp.text, "lxml")
        if name.startswith("ebay"):
            items = soup.select("li.s-item")
            print(f"  [{len(items):3d} items] {name}")
            if items:
                title = items[0].select_one(".s-item__title")
                price = items[0].select_one(".s-item__price")
                print(f"       eg: {title.get_text(strip=True)[:50] if title else 'N/A'} / {price.get_text(strip=True)[:20] if price else 'N/A'}")
        else:
            # Amazon
            items = soup.select("[data-component-type='s-search-result']")
            print(f"  [{len(items):3d} items] {name}")
    except Exception as e:
        print(f"  [ERR] {name}: {e}")
