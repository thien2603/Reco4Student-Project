from bs4 import BeautifulSoup
from utils.cleaner import clean_price, clean_text


class NhatTaoCrawler:

    def crawl_listing(self, page, page_url):
        page.goto(page_url, timeout=60000, wait_until="domcontentloaded")
        page.wait_for_timeout(8000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        items = []

        # XenForo-based: li.discussionListItem
        cards = soup.select("li.discussionListItem")
        if not cards:
            cards = soup.select("li[class*='discussion']")
        if not cards:
            # Search for thread links in main content
            content = soup.select_one(".mainContent") or soup
            for a in content.find_all("a", href=True):
                href = a.get("href", "")
                text = a.get_text(strip=True)
                if "/threads/" in href.lower() or "/t-" in href.lower():
                    if len(text) > 15:
                        items.append({
                            "title": clean_text(text),
                            "price": None,
                            "url": href if href.startswith("http") else f"https://www.nhattao.com{href}",
                        })
            return items

        for card in cards:
            try:
                title_el = card.select_one("a.title")
                link_el = title_el or card.select_one("a[href*='thread']")
                if not link_el:
                    continue
                href = link_el.get("href", "")
                if not href.startswith("http"):
                    href = "https://www.nhattao.com" + href
                items.append({
                    "title": clean_text(title_el.get_text(strip=True)) if title_el else None,
                    "price": None,
                    "url": href,
                })
            except Exception:
                pass

        return items

    def crawl_detail(self, page, url):
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        soup = BeautifulSoup(html, "lxml")

        desc_el = soup.select_one(".messageContent") or soup.select_one("article .content")
        images = []
        seen = set()
        if desc_el:
            for img in desc_el.select("img[src]"):
                src = img.get("src", "")
                if src and ("nhattao.com" in src or "nhattao" in src) and not any(x in src.lower() for x in ["icon", "avatar"]):
                    if src not in seen:
                        seen.add(src)
                        images.append(src)

        price_el = soup.select_one(".price") or soup.select_one(".listingPrice")

        return {
            "description": clean_text(desc_el.get_text(strip=True)) if desc_el else None,
            "images": images[:8],
            "condition": None,
        }
