# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # First get all thread URLs from laptop-phu-kien
    page.goto("https://5giay.vn/laptop-phu-kien/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")

    items = soup.select("li.discussionListItem")
    print(f"Total items: {len(items)}")

    # Find price elements in the listing items
    threads_info = []
    for item in items:
        # Title
        title_el = item.select_one("a.avatarN")
        title = title_el.get("title", "") or title_el.get_text(strip=True) if title_el else None
        href = title_el.get("href", "") if title_el else ""
        if not href.startswith("http"):
            href = "https://5giay.vn/" + href.lstrip("/")

        # Price - check various possible locations
        price_el = item.select_one(".price") or item.select_one("[class*='price']") or item.select_one(".discussionListItem .price")
        price = price_el.get_text(strip=True) if price_el else None

        threads_info.append({
            "title": title,
            "price": price,
            "url": href,
        })

        if price:
            print(f"  HAS PRICE: {title[:40] if title else 'N/A'} -> {price}")

    print(f"\nItems with prices: {sum(1 for t in threads_info if t['price'])} / {len(threads_info)}")

    # Also check the main div structure of first item
    print("\n\nStructure of first item:")
    first = items[0]
    for child in first.find_all("div", recursive=False):
        cls = " ".join(child.get("class", []))
        txt = child.get_text(strip=True)[:100]
        print(f"  <div class='{cls}'> {txt}")

    # Now visit a detail page
    if threads_info and threads_info[0]["url"]:
        print(f"\n\nVisiting detail page: {threads_info[0]['url']}")
        page.goto(threads_info[0]["url"], wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html2 = page.content()
        soup2 = BeautifulSoup(html2, "lxml")

        # Check for error
        is_error = bool(soup2.find("div", class_="error_not_found"))
        print(f"  Error: {is_error}")

        if not is_error:
            # Find description content
            desc = soup2.select_one(".messageContent") or soup2.select_one(".postContent") or soup2.select_one("article .content") or soup2.select_one("blockquote.messageText")
            if desc:
                print(f"  Description: {desc.get_text(strip=True)[:200]}")
            else:
                print("  No description element found")

            # Find images
            images = []
            if desc:
                for img in desc.select("img[src]"):
                    src = img.get("src", "")
                    if src and not any(x in src.lower() for x in ["icon", "avatar", "logo", "emoji"]) and not src.startswith("data:"):
                        images.append(src)
            print(f"  Images in desc: {len(images)}")
            if images:
                for img in images[:3]:
                    print(f"    {img[:80]}")

            # Find price on detail page
            price_detail = soup2.select_one(".price") or soup2.select_one("[class*='price']") or soup2.select_one("span[class*='currency']")
            if price_detail:
                print(f"  Detail price: {price_detail.get_text(strip=True)[:50]}")
            else:
                print("  No price on detail page")

            # Find condition
            print("  Looking for condition...")
            for sel in [".condition", "[class*='condition']", ".status", "[class*='status']"]:
                el = soup2.select_one(sel)
                if el:
                    print(f"    {sel}: {el.get_text(strip=True)[:50]}")

            # Save HTML for reference
            with open("5giay_detail.html", "w", encoding="utf-8") as f:
                f.write(html2)
            print("  Saved to 5giay_detail.html")

    browser.close()
