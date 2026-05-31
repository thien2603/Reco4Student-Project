# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # Check phu-kien (redirected to in the last test)
    page.goto("https://5giay.vn/phu-kien/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    is_error = bool(soup.find("div", class_="error_not_found"))
    items = soup.select("li.discussionListItem")
    title = soup.title.get_text(strip=True) if soup.title else ""
    print(f"phu-kien: err={is_error}, items={len(items)}, {title}")

    # Check dien-may 
    page.goto("https://5giay.vn/categories/dien-may.154/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    is_error = bool(soup.find("div", class_="error_not_found"))
    items = soup.select("li.discussionListItem")
    print(f"dien-may cat: err={is_error}, items={len(items)}")
    # Find sub-forums
    if not is_error:
        for li in soup.select("ol.nodeList li.node"):
            for a in li.find_all("a", href=True):
                h = a.get("href", "")
                t = a.get_text(strip=True)
                if t and len(t) > 3 and "/" not in h.rstrip("/") and not h.startswith("/") and not h.startswith("http"):
                    print(f"  sub-forum: {h} -> {t}")

    # Use search for sach
    page.goto("https://5giay.vn/search/", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    search_input = page.locator("#ctrl_keywords")
    if search_input.count() > 0:
        search_input.fill("sách giáo trình")
        page.wait_for_timeout(500)
        page.keyboard.press("Enter")
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")
        items = soup.select("li.discussionListItem")
        links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
        print(f"search sách: items={len(items)}, links={len(links)}")
    else:
        print("search input not found")

    browser.close()
