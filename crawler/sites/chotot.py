from bs4 import BeautifulSoup

from utils.cleaner import clean_price, clean_text


class ChoTotCrawler:

    def __init__(self):
        self.base_url = "https://www.chotot.com"

    def crawl_listing(self, page, page_url):
        page.goto(page_url, timeout=60000)
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_timeout(8000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        items = []
        cards = soup.select("a.cwv3xk0")

        for card in cards:
            try:
                title_el = card.select_one("h2")
                price_el = card.select_one("div.s3f35hz")
                location_el = card.select_one("div.ammx6t8")
                date_el = card.select_one("span.c1u6gyxh.tx5yyjc")
                if date_el and "tin ưu tiên" in date_el.get_text(strip=True).lower():
                    date_el = card.select_one("span.c1u6gyxh:not(.tx5yyjc)")
                if not date_el or not date_el.get_text(strip=True):
                    for span in card.select("span.c1u6gyxh"):
                        txt = span.get_text(strip=True)
                        if any(w in txt.lower() for w in ["ngày", "giờ", "phút", "trước"]):
                            date_el = span
                            break

                href = card.get("href")
                item_url = self.base_url + href if href and href.startswith("/") else href

                item = {
                    "title": clean_text(title_el.text) if title_el else None,
                    "price": clean_price(price_el.text) if price_el else None,
                    "url": item_url,
                    "location": clean_text(location_el.text) if location_el else None,
                    "date_posted": clean_text(date_el.text) if date_el else None,
                }
                items.append(item)
            except Exception as e:
                print("  Parse card error:", e)

        return items

    def crawl_detail(self, page, url):
        page.goto(url, timeout=60000)
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        desc_el = soup.select_one("p.c90nk1b")

        images = []
        seen = set()
        for img in soup.select("img[src]"):
            src = img.get("src")
            if src and "cdn.chotot.com" in src and ("preset:view" in src or "preset:listing" in src):
                if src not in seen:
                    seen.add(src)
                    images.append(src)

        condition = None
        for div in soup.select("div.p74axq8"):
            text = div.get_text(strip=True)
            if text.startswith("Tình trạng:"):
                condition = text.replace("Tình trạng:", "").strip()
                break
        if not condition:
            for div in soup.select("div.psxqsiz"):
                if "Tình trạng" in div.get_text(strip=True):
                    sibling = div.find_next_sibling("div")
                    if sibling:
                        condition = sibling.get_text(strip=True)
                        break

        return {
            "description": clean_text(desc_el.text) if desc_el else None,
            "images": images,
            "condition": condition,
        }
