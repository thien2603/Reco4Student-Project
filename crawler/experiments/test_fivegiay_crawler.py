# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from sites.fivegiay import FiveGiayCrawler

crawler = FiveGiayCrawler()

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # Test laptop category
    print("=== Test laptop-phu-kien ===")
    items = crawler.crawl_listing(page, "https://5giay.vn/laptop-phu-kien/")
    print(f"Items: {len(items)}")
    if items:
        print(f"First item:")
        print(f"  title: {items[0].get('title','')[:60]}")
        print(f"  price: {items[0].get('price')}")
        print(f"  location: {items[0].get('location')}")
        print(f"  url: {items[0].get('url','')[:60]}")

        # Test detail
        print(f"\n=== Detail page ===")
        detail = crawler.crawl_detail(page, items[0]["url"])
        print(f"  description: {str(detail.get('description',''))[:100]}")
        print(f"  images: {len(detail.get('images',[]))}")
        print(f"  date_posted: {detail.get('date_posted')}")

    # Test mobile category
    print("\n=== Test mobile ===")
    items2 = crawler.crawl_listing(page, "https://5giay.vn/mobile/")
    print(f"Items: {len(items2)}")
    if items2:
        print(f"First item:")
        print(f"  title: {items2[0].get('title','')[:60]}")
        print(f"  price: {items2[0].get('price')}")

    # Test pagination
    print(f"\n=== Test pagination ===")
    next_url = crawler.next_page_url("https://5giay.vn/laptop-phu-kien/")
    print(f"Next page URL: {next_url}")
    items3 = crawler.crawl_listing(page, next_url)
    print(f"Page 2 items: {len(items3)}")

    browser.close()
