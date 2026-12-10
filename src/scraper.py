from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

catalog = "https://www.chacomer.com.py/deportes/accesorios.html?p={page}"
cards = "li.item.product.product-item"
next_page = ".pages-item-next a.action.next"


def optional_text(card, selector):
    fields = card.find_elements(By.CSS_SELECTOR, selector)
    return fields[0].get_property("textContent").strip() if fields else None


def price_amount(card, price_type):
    fields = card.find_elements(By.CSS_SELECTOR, f".price-box [data-price-type='{price_type}']")
    return fields[0].get_attribute("data-price-amount") if fields else None


options = webdriver.ChromeOptions()
options.add_argument("--headless")
if Path("/.dockerenv").exists():
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
if Path("/usr/bin/chromium").exists():
    options.binary_location = "/usr/bin/chromium"

with webdriver.Chrome(options=options) as browser:
    wait = WebDriverWait(browser, 15)
    rows, seen, page = [], set(), 1
    while True:
        browser.get(catalog.format(page=page))
        wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, cards))
        category = browser.find_element(By.CSS_SELECTOR, ".page-title span.base").get_property("textContent").strip()
        fresh = 0
        for card in browser.find_elements(By.CSS_SELECTOR, cards):
            link = card.find_element(By.CSS_SELECTOR, "a.product-item-link")
            url = link.get_attribute("href").split("?")[0].split("#")[0]
            if url in seen:
                continue
            seen.add(url)
            fresh += 1
            ids = card.find_elements(By.CSS_SELECTOR, ".price-box[data-product-id]")
            rows.append({
                "name": link.get_property("textContent").strip(),
                "url": url,
                "category": category,
                "brand": optional_text(card, ".product-item-brand span"),
                "product_id": ids[0].get_attribute("data-product-id") if ids else None,
                "price": price_amount(card, "finalPrice"),
                "old_price": price_amount(card, "oldPrice"),
                "discount": optional_text(card, ".special-price-discount"),
            })
        print(f"scraped page {page}: {fresh} new cards")
        if not fresh or not browser.find_elements(By.CSS_SELECTOR, next_page):
            break
        page += 1

pd.DataFrame(rows).to_json("data/raw.json", orient="records", force_ascii=False)
print(f"scraped {len(rows)} product cards with Selenium")
