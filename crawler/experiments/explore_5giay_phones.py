# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    urls_to_try = [
        ("dien-thoai short", "https://5giay.vn/dien-thoai/"),
        ("dien-thoai-2", "https://5giay.vn/dien-thoai-2/"),
        ("dien-thoai-di-dong", "https://5giay.vn/dien-thoai-di-dong/"),
        ("phone", "https://5giay.vn/phone/"),
        ("dtdd", "https://5giay.vn/dtdd/"),
        ("dt", "https://5giay.vn/dt/"),
        # Search-based approach
        ("search laptop", "https://5giay.vn/search/?q=laptop&order=date&t=post"),
        ("search dien thoai", "https://5giay.vn/search/?q=%C4%91i%E1%BB%87n+tho%E1%BA%A1i&order=date&t=post"),
        ("search sach", "https://5giay.vn/search/?q=s%C3%A1ch+gi%C3%A1o+tr%C3%ACnh&order=date&t=post"),
        ("search ban ghe", "https://5giay.vn/search/?q=b%C3%A0n+gh%E1%BA%BF+h%E1%BB%8Dc+t%E1%BA%ADp&order=date&t=post"),
        ("search phu kien", "https://5giay.vn/search/?q=ph%E1%BB%A5+ki%E1%BB%87n&order=date&t=post"),
        ("search do gia dung", "https://5giay.vn/search/?q=%C4%91%E1%BB%93+gia+d%E1%BB%A5ng&order=date&t=post"),
    ]

    for name, url in urls_to_try:
        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")

            is_error = bool(soup.find("div", class_="error_not_found"))
            items = soup.select("li.discussionListItem")
            thread_links = len([a for a in soup.find_all("a", href=True) if "threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15])
            title = soup.title.get_text(strip=True)[:50] if soup.title else "N/A"
            
            print(f"  [{len(items):3d} items] [{thread_links:3d} links] {name:30s} | err={is_error} | {title}")
        except Exception as e:
            print(f"  [ERR] {name:30s} | {str(e)[:40]}")

    browser.close()
