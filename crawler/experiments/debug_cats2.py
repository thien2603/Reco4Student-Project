# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://www.chotot.com/mua-ban-sach-giao-trinh-tp-ho-chi-minh", timeout=60000)
    page.wait_for_load_state("domcontentloaded")
    page.wait_for_timeout(8000)
    
    print(f"Final URL: {page.url}")
    print(f"Title: {page.title()}")
    
    body_text = page.inner_text("body")
    print(f"\nBody text (first 1000 chars):\n{body_text[:1000]}")
    
    browser.close()
