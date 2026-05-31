# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

test_urls = [
    # 5Giay - different URL formats
    ("5giay: home", "https://www.5giay.vn"),
    ("5giay: no www", "https://5giay.vn"),
    ("5giay: forums laptop", "https://www.5giay.vn/forums/do-dien-tu-vi-tinh-laptop.92/"),
    ("5giay: threads laptop", "https://www.5giay.vn/threads/do-dien-tu-vi-tinh-laptop.92/"),
    # Nhattao - different URLs
    ("nhattao: home", "https://www.nhattao.com"),
    ("nhattao: forums laptop", "https://www.nhattao.com/f/laptop-moi-cu.71/"),
    ("nhattao: category laptop", "https://www.nhattao.com/c/laptop.71/"),
    # Other VN sites
    ("muare: laptop", "https://muare.vn/laptop-cu"),
    ("vatgia: laptop", "https://vatgia.com/laptop+cu/"),
    # International
    ("mercari: laptop", "https://www.mercari.com/search/?keyword=laptop"),
    ("offerup: laptop", "https://offerup.com/search/?q=laptop"),
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
    page = browser.new_page()
    page.set_default_timeout(30000)
    page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
    """)

    for name, url in test_urls:
        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(8000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")

            links = soup.find_all("a", href=True)
            text_links = [a for a in links if a.get_text(strip=True) and len(a.get_text(strip=True)) > 15]
            title = soup.title.get_text(strip=True)[:60] if soup.title else "N/A"
            body_text = str(soup.get_text()[:200].lower())

            # Check for errors/blocks
            errors = []
            if any(k in body_text for k in ["captcha", "blocked", "verify", "denied"]):
                errors.append("BLOCKED")
            if "error_not_found" in body_text or "not found" in body_text[:100]:
                errors.append("404")
            if "403 forbidden" in body_text:
                errors.append("403")

            status = ",".join(errors) if errors else "OK"
            print(f"  [{len(text_links):4d} links] {name:40s} | {title:40s} | {status}")
        except Exception as e:
            print(f"  [ERR] {name:40s} | {str(e)[:50]}")

    browser.close()
