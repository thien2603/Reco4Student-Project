import requests
from bs4 import BeautifulSoup

from utils.cleaner import clean_price, clean_text


class MuaBanCrawler:

    def crawl_listing(self, url):

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        resp = requests.get(url, headers=headers)

        soup = BeautifulSoup(resp.text, "lxml")

        items = []

        cards = soup.select(".list-item-container")

        for card in cards:

            try:
                title_el = card.select_one(".list-item__title")
                price_el = card.select_one(".list-item__price")
                link_el = card.select_one("a")

                item = {
                    "title": clean_text(title_el.text) if title_el else None,
                    "price": clean_price(price_el.text) if price_el else None,
                    "url": link_el.get("href") if link_el else None
                }

                items.append(item)

            except Exception as e:
                print(e)

        return items
