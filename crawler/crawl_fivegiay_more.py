# -*- coding: utf-8 -*-
import sys, io, json, time, random
from datetime import datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from playwright.sync_api import sync_playwright
from sites.fivegiay import FiveGiayCrawler

OUTPUT = "fivegiay_items.json"
crawler = FiveGiayCrawler()

# Load existing data
existing = []
try:
    with open(OUTPUT, "r", encoding="utf-8") as f:
        existing = json.load(f)
    print(f"Loaded {len(existing)} existing items")
except:
    print("No existing data, starting fresh")

existing_urls = {item["url"] for item in existing}

TARGETS = {
    "do-gia-dung": {"url": "https://5giay.vn/dien-tu-dien-lanh-am-thanh/", "target": 40},
    "phu-kien":    {"url": "https://5giay.vn/phu-kien-dien-thoai/",        "target": 40},
}

all_items = list(existing)

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    for cat_slug, info in TARGETS.items():
        target = info["target"]
        url = info["url"]
        collected = 0
        page_num = 0

        print(f"\n{'='*50}")
        print(f"  {cat_slug}  target={target}")
        print(f"{'='*50}")

        while collected < target:
            page_num += 1
            page_url = crawler.next_page_url(url) if page_num > 1 else url

            try:
                items = crawler.crawl_listing(page, page_url)
            except Exception as e:
                print(f"  [Page {page_num}] Error: {e}")
                time.sleep(3)
                break

            if not items:
                print(f"  [Page {page_num}] No more items.")
                break

            print(f"  [Page {page_num}] +{len(items)} items")

            for item in items:
                if collected >= target:
                    break

                if item["url"] in existing_urls or item["url"] in {x["url"] for x in all_items} or not item["price"]:
                    continue

                try:
                    detail = crawler.crawl_detail(page, item["url"])
                    if detail is None:
                        continue
                    item.update(detail)
                    item["category"] = cat_slug
                    item["source"] = "5giay"
                    item["crawled_at"] = datetime.now().isoformat()
                    all_items.append(item)
                    collected += 1

                    title_preview = (item.get("title") or "")[:35]
                    sys.stdout.write(f"\r  {collected}/{target} | {title_preview}")
                    sys.stdout.flush()

                    if len(all_items) % 20 == 0:
                        with open(OUTPUT, "w", encoding="utf-8") as f:
                            json.dump(all_items, f, ensure_ascii=False, indent=2)

                    time.sleep(random.uniform(0.8, 1.5))

                except Exception as e:
                    print(f"\n  [!] Skip: {e}")
                    time.sleep(1)

            time.sleep(random.uniform(1.5, 3.0))

        print(f"\n  \u2713 {cat_slug}: collected {collected}")

    browser.close()

with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(all_items, f, ensure_ascii=False, indent=2)

print(f"\n{'='*50}")
print(f"  Total from 5giay: {len(all_items)}")
cats = {}
for item in all_items:
    c = item.get("category", "?")
    cats[c] = cats.get(c, 0) + 1
for c, n in sorted(cats.items()):
    print(f"    {c}: {n}")
print(f"  Saved to: {OUTPUT}")
