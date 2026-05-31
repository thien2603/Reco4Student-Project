from bs4 import BeautifulSoup
from utils.cleaner import clean_price, clean_text


class EbayCrawler:

    def __init__(self):
        self.base_url = "https://www.ebay.com"

    def crawl_listing(self, page, page_url):
        page.goto(page_url, timeout=60000, wait_until="domcontentloaded")
        page.wait_for_timeout(8000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        items = []
        cards = soup.select("li.s-item")

        for card in cards:
            try:
                title_el = card.select_one(".s-item__title")
                price_el = card.select_one(".s-item__price")
                link_el = card.select_one("a.s-item__link")

                if not link_el or not title_el:
                    continue

                title = title_el.get_text(strip=True)
                if not title or title.lower() == "shop on ebay":
                    continue

                href = link_el.get("href", "")
                # Skip non-item links (ads, etc.)
                if "sch/i.html" in href or "ebay.com/b/" in href:
                    continue

                items.append({
                    "title": clean_text(title),
                    "price": clean_price(price_el.get_text(strip=True)) if price_el else None,
                    "url": href.split("?")[0],
                })
            except Exception as e:
                pass

        return items

    def crawl_detail(self, page, url):
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        desc_el = soup.select_one("#desc_ifr") or soup.select_one(".item-description")
        desc_text = None
        if desc_el:
            desc_text = desc_el.get_text(strip=True)
        if not desc_text:
            # Try meta description
            meta = soup.find("meta", attrs={"name": "description"})
            if meta:
                desc_text = meta.get("content")

        images = []
        seen = set()
        for img in soup.select("img[src]"):
            src = img.get("src", "")
            if "ir.ebaystatic.com" in src or "i.ebayimg.com" in src:
                if src not in seen:
                    seen.add(src)
                    images.append(src)

        # eBay USED items have condition in the title typically
        condition = None
        cond_el = soup.select_one(".item-condition .cond")
        if cond_el:
            condition = cond_el.get_text(strip=True)

        return {
            "description": clean_text(desc_text) if desc_text else None,
            "images": images[:8],
            "condition": condition,
        }
