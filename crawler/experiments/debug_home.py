# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://www.chotot.com", timeout=60000)
    page.wait_for_timeout(8000)
    
    print(f"Title: {page.title()}")
    
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    
    # Find all links that look like category links
    for a in soup.find_all("a", href=True):
        href = a["href"]
        text = a.get_text(strip=True)
        if href.startswith("/mua-ban-") and len(text) > 5 and len(text) < 40:
            print(f"  {href:60s} | {text}")
    
    browser.close()
