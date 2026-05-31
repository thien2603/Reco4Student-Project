# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

sites = [
    ("5giay laptop", "https://www.5giay.vn/threads/do-dien-tu-vi-tinh-laptop.92/"),
    ("5giay sach", "https://www.5giay.vn/threads/sach-truyen.58/"),
    ("5giay ban-ghe", "https://www.5giay.vn/threads/noi-that.39/"),
    ("5giay phu-kien", "https://www.5giay.vn/threads/phu-kien-may-tinh.260/"),
    ("5giay do-gia-dung", "https://www.5giay.vn/threads/do-gia-dung.62/"),
    ("nhattao laptop", "https://www.nhattao.com/f/laptop-moi-cu.71/"),
    ("ebay vietnam", "https://www.ebay.com/sch/i.html?_from=R40&_trksid=p4432023.m570.l1313&_nkw=used+laptop+intel+i5&_sacat=0"),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    for name, url in sites:
        try:
            page.goto(url, timeout=30000, wait_until="domcontentloaded")
            page.wait_for_timeout(6000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")
            links = soup.find_all("a", href=True)
            title_count = sum(1 for a in links if a.get_text(strip=True) and len(a.get_text(strip=True)) > 15)
            h2_count = len(soup.find_all(["h2", "h3", "h4"]))
            print(f"  [{title_count:4d} links, {h2_count:3d} h2/h3/h4] {name}")
        except Exception as e:
            print(f"  [ERROR] {name}: {e}")

    browser.close()
