# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import requests
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

resp = requests.get(
    "https://www.ebay.com/sch/i.html?_nkw=laptop&LH_ItemCondition=4&_sop=15",
    headers=headers, timeout=30
)
print("Status:", resp.status_code)
print("Length:", len(resp.text))
print("Has s-item:", "s-item" in resp.text)
print("Has ebay items:", "ebay-items" in resp.text)

# Check a few parts
soup = BeautifulSoup(resp.text, "lxml")
items = soup.select("li.s-item")
h2s = soup.find_all("h2")
h3s = soup.find_all("h3")
print(f"s-item count: {len(items)}")
print(f"h2 count: {len(h2s)}")
print(f"h3 count: {len(h3s)}")
for h in h2s[:3]:
    txt = h.get_text(strip=True)
    if txt:
        print(f"  h2: {txt[:60]}")
for h in h3s[:3]:
    txt = h.get_text(strip=True)
    if txt:
        print(f"  h3: {txt[:60]}")

# Check if blocked
for kw in ["captcha", "blocked", "denied", "verify", "robot", "automated"]:
    if kw in resp.text.lower()[:10000]:
        print(f"  BLOCKED KEYWORD: {kw}")
