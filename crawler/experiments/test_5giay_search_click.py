# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    page.goto("https://5giay.vn/search/", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    # Fill the main search input
    input_el = page.locator("#ctrl_keywords")
    input_el.fill("sách giáo trình")
    page.wait_for_timeout(500)

    # Click search button
    submit_btn = page.locator("input[value='Tìm'][type='submit']")
    if submit_btn.count() > 0:
        submit_btn.click()
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")
        items = soup.select("li.discussionListItem")
        links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
        print(f"search: items={len(items)}, links={len(links)}")
    else:
        print("Submit button not found")

    # Also test sub-forums
    for name, url in [
        ("dien-tu-dien-lanh", "https://5giay.vn/dien-tu-dien-lanh-am-thanh/"),
        ("ve-chai-dien-tu", "https://5giay.vn/ve-chai-dien-tu/"),
    ]:
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")
        is_error = bool(soup.find("div", class_="error_not_found"))
        items = soup.select("li.discussionListItem")
        title = soup.title.get_text(strip=True)[:50] if soup.title else ""
        print(f"{name}: err={is_error}, items={len(items)}, {title}")

    browser.close()
