from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

from utils.cleaner import clean_price, clean_text
from utils.browser import random_sleep


class CarousellCrawler:

    def __init__(self):
        self.base_url = "https://www.carousell.com"

    def crawl_listing(self, page_url):

        items = []

        with sync_playwright() as p:

            browser = p.chromium.launch(headless=True)

            page = browser.new_page()

            page.goto(page_url, timeout=60000)

            page.wait_for_timeout(5000)

            html = page.content()

            soup = BeautifulSoup(html, "lxml")

            cards = soup.select("[data-testid='listing-card']")

            for card in cards:

                try:
                    title_el = card.select_one("p")
                    price_el = card.select_one("[data-testid='price']")
                    link_el = card.select_one("a")

                    if not link_el:
                        continue

                    href = link_el.get("href")
                    item_url = href if href.startswith("http") else self.base_url + href

                    item = {
                        "title": clean_text(title_el.text) if title_el else None,
                        "price": clean_price(price_el.text) if price_el else None,
                        "url": item_url
                    }

                    items.append(item)

                except Exception as e:
                    print("Parse card error:", e)

            browser.close()

        return items
