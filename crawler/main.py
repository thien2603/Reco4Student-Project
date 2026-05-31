import json
import time
import random
import sys
from datetime import datetime

from playwright.sync_api import sync_playwright

from sites.chotot import ChoTotCrawler
from sites.fivegiay import FiveGiayCrawler
from utils.simulate import generate_users, simulate_interactions

CRAWL_TARGETS = {
    "chotot": {
        "crawler_cls": ChoTotCrawler,
        "categories": {
            "laptop-cu":      {"url": "https://www.chotot.com/mua-ban-laptop-tp-ho-chi-minh",                              "target": 350},
            "dien-thoai-cu":  {"url": "https://www.chotot.com/mua-ban-dien-thoai-tp-ho-chi-minh",                          "target": 350},
            "sach-giao-trinh":{"url": "https://www.chotot.com/mua-ban?q=s%C3%A1ch+gi%C3%A1o+tr%C3%ACnh",                   "target": 130},
            "ban-ghe-hoc-tap":{"url": "https://www.chotot.com/mua-ban?q=b%C3%A0n+gh%E1%BA%BF+h%E1%BB%8Dc+t%E1%BA%ADp",    "target": 130},
            "phu-kien":       {"url": "https://www.chotot.com/mua-ban?q=ph%E1%BB%A5+ki%E1%BB%87n+m%C3%A1y+t%C3%ADnh",    "target": 130},
            "do-gia-dung":    {"url": "https://www.chotot.com/mua-ban?q=%C4%91%E1%BB%93+gia+d%E1%BB%A5ng+nh%E1%BB%8F",   "target": 130},
        }
    },
    "5giay": {
        "crawler_cls": FiveGiayCrawler,
        "categories": {
            "laptop-cu":      {"url": "https://5giay.vn/laptop-phu-kien/",                "target": 200},
            "dien-thoai-cu":  {"url": "https://5giay.vn/mobile/",                          "target": 200},
            "do-gia-dung":    {"url": "https://5giay.vn/dien-tu-dien-lanh-am-thanh/",      "target": 100},
            "phu-kien":       {"url": "https://5giay.vn/phu-kien-dien-thoai/",             "target": 100},
            "sach-giao-trinh": {"url": "https://5giay.vn/forums/linh-tinh.32/",            "target": 50},
            "ban-ghe-hoc-tap": {"url": "https://5giay.vn/forums/noi-that-5giay.202/",      "target": 50},
        }
    }
}

OUTPUT_FILE = f"crawled_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
total_crawled = 0
total_target = sum(c["target"] for s in CRAWL_TARGETS.values() for c in s["categories"].values())


def save_progress(items, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


all_items = []

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()

    # warm up
    page.goto("https://www.chotot.com", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(3000)

    for site_name, site_config in CRAWL_TARGETS.items():
        crawler = site_config["crawler_cls"]()

        for cat_slug, cat_info in site_config["categories"].items():
            target = cat_info["target"]
            url = cat_info["url"]
            collected = 0
            page_num = 0
            seen_urls = set()

            print(f"\n{'='*60}")
            print(f"  {site_name} / {cat_slug}  —  target: {target}")
            print(f"{'='*60}")

            while collected < target:
                page_num += 1
                if site_name == "5giay":
                    page_url = crawler.next_page_url(url) if page_num > 1 else url
                else:
                    sep = "&" if "?" in url else "?"
                    page_url = f"{url}{sep}page={page_num}" if page_num > 1 else url

                try:
                    items = crawler.crawl_listing(page, page_url)
                except Exception as e:
                    print(f"\n  [Page {page_num}] Error: {e}")
                    time.sleep(5)
                    break

                if not items:
                    print(f"  [Page {page_num}] No more items.")
                    break

                print(f"  [Page {page_num}] +{len(items)} items from page")

                for item in items:
                    if collected >= target:
                        break

                    if item["url"] in seen_urls:
                        continue
                    seen_urls.add(item["url"])

                    try:
                        detail = crawler.crawl_detail(page, item["url"])
                        item.update(detail)
                        item["category"] = cat_slug
                        item["source"] = site_name
                        item["crawled_at"] = datetime.now().isoformat()

                        all_items.append(item)
                        collected += 1
                        total_crawled += 1

                        pct = total_crawled / total_target * 100
                        sys.stdout.write(
                            f"\r  Progress: {total_crawled}/{total_target} ({pct:.1f}%) "
                            f"| {cat_slug}: {collected}/{target} "
                            f"| {item['title'][:40]}"
                        )
                        sys.stdout.flush()

                        if total_crawled % 30 == 0:
                            save_progress(all_items, OUTPUT_FILE)

                        time.sleep(random.uniform(1.5, 3.0))

                    except Exception as e:
                        print(f"\n  [!] Error on item: {e}")
                        time.sleep(2)

                time.sleep(random.uniform(2.0, 4.0))

            print(f"\n  \u2713 {cat_slug}: {collected} items collected")

        save_progress(all_items, OUTPUT_FILE)

    browser.close()

save_progress(all_items, OUTPUT_FILE)

print(f"\n{'='*60}")
print(f"  DONE! Total items: {len(all_items)}")
print(f"  Saved to: {OUTPUT_FILE}")
print(f"{'='*60}")

if all_items:
    cats = {}
    for item in all_items:
        c = item.get("category", "unknown")
        cats[c] = cats.get(c, 0) + 1
    print("\n  Breakdown by category:")
    for c, n in sorted(cats.items()):
        print(f"    {c}: {n}")

    # Add item_id
    source_counter = {}
    for item in all_items:
        src = item.get("source", "unknown").upper()
        source_counter[src] = source_counter.get(src, 0) + 1
        item["item_id"] = "%s_%03d" % (src, source_counter[src])

    # Build text field for vector search
    for item in all_items:
        text_parts = [
            item.get("title", ""),
            item.get("description", ""),
            item.get("category", ""),
            "condition:" + item.get("condition", "") if item.get("condition") else "",
            "location:" + item.get("location", "") if item.get("location") else "",
            "price:%d" % item.get("price", 0) if item.get("price") else "",
        ]
        item["text"] = " | ".join(p for p in text_parts if p)
        item["embedding"] = []

    print("\n  Generating simulated users & interactions...")
    users = generate_users(500)
    interactions = simulate_interactions(all_items, users, 20, 100)
    print(f"  Users: {len(users)}, Interactions: {len(interactions)}")

    combined = {
        "generated_at": datetime.now().isoformat(),
        "total_items": len(all_items),
        "items": all_items,
        "users": users,
        "interactions": interactions,
    }
    combined_path = OUTPUT_FILE.replace(".json", "_full.json")
    with open(combined_path, "w", encoding="utf-8") as f:
        json.dump(combined, f, ensure_ascii=False, indent=2)
    print(f"  Combined data saved to: {combined_path}")
