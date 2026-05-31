# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from playwright.sync_api import sync_playwright
from sites.fivegiay import FiveGiayCrawler

crawler = FiveGiayCrawler()
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    items = crawler.crawl_listing(page, "https://5giay.vn/laptop-phu-kien/")
    print(f"Items: {len(items)}")
    for item in items[:5]:
        print(f'  title={item["title"][:50]} | price={item["price"]} | location={item["location"]}')
    browser.close()
