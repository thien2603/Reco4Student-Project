# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://5giay.vn/laptop-phu-kien/", wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    html = page.content()
    soup = BeautifulSoup(html, "lxml")
    items = soup.select("li.discussionListItem")

    main = items[0].select_one("div.listBlock.main")
    print("=== ALL child nodes of listBlock.main ===")
    for child in main.children:
        if child.name:
            cls = " ".join(child.get("class", []))
            print("  <%s class='%s'>" % (child.name, cls))
            for sub in child.children:
                if sub.name:
                    scls = " ".join(sub.get("class", []))
                    txt = sub.get_text(strip=True)[:80]
                    print("    <%s class='%s'> %s" % (sub.name, scls, txt))
                elif sub.string and sub.string.strip():
                    print("    [TEXT] '%s'" % sub.string.strip()[:80])
        elif child.string and child.string.strip():
            print("  [TEXT] '%s'" % child.string.strip()[:80])

    print()
    print("=== Raw HTML around ID and price ===")
    html_str = str(main)
    # Find ID:
    idx = html_str.find("ID:")
    if idx >= 0:
        print(html_str[max(0,idx-100):idx+100])
    browser.close()
