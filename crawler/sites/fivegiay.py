from bs4 import BeautifulSoup
from utils.cleaner import clean_price, clean_text
import re


class FiveGiayCrawler:

    CATEGORY_MAP = {
        "laptop-cu": "https://5giay.vn/laptop-phu-kien/",
        "dien-thoai-cu": "https://5giay.vn/mobile/",
        "do-gia-dung": "https://5giay.vn/dien-tu-dien-lanh-am-thanh/",
        "phu-kien": "https://5giay.vn/phu-kien-dien-thoai/",
        "sach-giao-trinh": "https://5giay.vn/forums/linh-tinh.32/",
        "ban-ghe-hoc-tap": "https://5giay.vn/forums/noi-that-5giay.202/",
    }

    def crawl_listing(self, page, page_url):
        page.goto(page_url, timeout=60000, wait_until="domcontentloaded")
        page.wait_for_timeout(8000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        items = []
        cards = soup.select("li.discussionListItem")

        for card in cards:
            try:
                title_link = card.select_one("a.avatarN")
                if not title_link:
                    continue

                title = title_link.get("title", "")
                href = title_link.get("href", "")

                if not href.startswith("http"):
                    href = "https://5giay.vn/" + href.lstrip("/")

                # Thumbnail
                thumb_img = title_link.select_one("img")
                thumb_src = thumb_img.get("src", "") if thumb_img else ""
                if thumb_src and not thumb_src.startswith("http"):
                    thumb_src = "https://5giay.vn/" + thumb_src.lstrip("./")

                # Price from dedicated element
                price_el = card.select_one("span.showPrice")
                price = clean_price(price_el.get_text(strip=True)) if price_el else None
                if not price:
                    # Fallback: try to find in text
                    full_text = card.get_text(strip=True)
                    pm = re.search(r"(\d+)\s*tr", full_text, re.I)
                    if pm:
                        price = clean_price(pm.group(0))

                # Location from secondRow
                location = None
                loc_el = card.select_one(".locationPrefix")
                if loc_el:
                    loc = loc_el.get_text(strip=True)
                    if "TP." in loc or "Tp." in loc or "Hồ Chí" in loc:
                        location = "TP. Hồ Chí Minh"
                    else:
                        location = loc.strip()

                condition = None

                items.append({
                    "title": clean_text(title),
                    "price": price,
                    "location": location,
                    "condition": condition,
                    "url": href,
                    "images": [thumb_src] if thumb_src else [],
                })

            except Exception as e:
                pass

        return items

    def crawl_detail(self, page, url):
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        # Description from first message
        desc_el = soup.select_one("blockquote.messageText")
        desc_text = None
        if desc_el:
            desc_text = desc_el.get_text(strip=True)

        # Images from the first message
        images = []
        seen = set()
        first_message = soup.select_one("li.message")
        if first_message:
            for img in first_message.select("img[src]"):
                src = img.get("src", "")
                if src and not any(x in src.lower() for x in ["icon", "avatar", "logo", "emoji"]) and not src.startswith("data:"):
                    if src not in seen:
                        seen.add(src)
                        images.append(src)

        # Date from first message
        date_el = soup.select_one("span.DateTime")
        date_posted = date_el.get_text(strip=True) if date_el else None

        return {
            "description": clean_text(desc_text) if desc_text else None,
            "images": images[:8],
            "condition": None,
            "date_posted": date_posted,
        }

    def next_page_url(self, current_url):
        # URL format: https://5giay.vn/laptop-phu-kien/
        # Page 2: https://5giay.vn/laptop-phu-kien/page-2
        if "/page-" in current_url:
            match = re.search(r"page-(\d+)", current_url)
            if match:
                page_num = int(match.group(1))
                return current_url.replace(f"page-{page_num}", f"page-{page_num + 1}")
        else:
            return current_url.rstrip("/") + "/page-2"
