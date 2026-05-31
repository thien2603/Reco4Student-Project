# -*- coding: utf-8 -*-
import sys, io, random
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

urls = [
    ("ebay laptop (stealth)", "https://www.ebay.com/sch/i.html?_nkw=laptop&LH_ItemCondition=4&_sop=15"),
    ("ebay phone (stealth)", "https://www.ebay.com/sch/i.html?_nkw=iphone+used&_sop=15"),
    ("5giay laptop (stealth)", "https://www.5giay.vn/forums/do-dien-tu-vi-tinh-laptop.92/"),
    ("5giay phone (stealth)", "https://www.5giay.vn/forums/dien-thoai.93/"),
    ("nhattao laptop (stealth)", "https://www.nhattao.com/f/laptop-moi-cu.71/"),
    ("nhattao phone (stealth)", "https://www.nhattao.com/f/dien-thoai-di-dong.70/"),
    ("craigslist laptop", "https://saigon.craigslist.org/search/sya?query=laptop"),
]

user_agents = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        headless=True,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
        ]
    )

    context = browser.new_context(
        user_agent=random.choice(user_agents),
        viewport={"width": 1920, "height": 1080},
        locale="en-US",
    )

    # Remove webdriver
    context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
    """)

    page = context.new_page()
    page.set_default_timeout(30000)

    for name, url in urls:
        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(10000)
            html = page.content()
            soup = BeautifulSoup(html, "lxml")

            if "ebay" in name:
                items = soup.select("li.s-item")
                valid = 0
                for item in items:
                    t = item.select_one(".s-item__title")
                    if t and t.get_text(strip=True) and t.get_text(strip=True).lower() != "shop on ebay":
                        valid += 1
                print(f"  [{valid:4d} items] {name}")

                # Check if blocked
                body = soup.find("body")
                body_text = body.get_text()[:500].lower() if body else ""
                is_blocked = any(k in body_text for k in ["captcha", "blocked", "verify", "denied", "try again"])
                if is_blocked:
                    print(f"         >>> BLOCKED by eBay bot detection")
            elif "5giay" in name:
                err = soup.find("div", class_="error_not_found")
                links = [a for a in soup.find_all("a", href=True) if "/threads/" in a.get("href","") and len(a.get_text(strip=True)) > 15]
                print(f"  [err={1 if err else 0} links={len(links)}] {name}")
            elif "nhattao" in name:
                links = [a for a in soup.find_all("a", href=True) if ("/threads/" in a.get("href","") or "/t-" in a.get("href","")) and len(a.get_text(strip=True)) > 15]
                print(f"  [links={len(links)}] {name}")
            elif "craigslist" in name:
                items = soup.select(".result-row") or soup.select("li[class*='result']")
                print(f"  [{len(items)} items] {name}")
        except Exception as e:
            print(f"  [ERR] {name}: {e}")

    browser.close()
