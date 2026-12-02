from pathlib import Path
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

cards = ".product-card-list article.product-card"
more = ".container-catalog__pagination .arbuz-pagination-show-more"


def optional_text(card, selector):
    fields = card.find_elements(By.CSS_SELECTOR, selector)
    return fields[0].get_property("textContent").strip() if fields else None


options = webdriver.ChromeOptions()
options.add_argument("--headless")
if Path("/.dockerenv").exists():
    options.add_argument("--no-sandbox")

with webdriver.Chrome(options=options) as browser:
    browser.get("https://arbuz.kz/ru/almaty/catalog/cat/19986-moloko_slivki#/")
    wait = WebDriverWait(browser, 15)
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, ".container-catalog__pagination li.active"))
    category = browser.find_element(By.TAG_NAME, "h1").text
    while buttons := browser.find_elements(By.CSS_SELECTOR, more):
        count = len(browser.find_elements(By.CSS_SELECTOR, cards))
        browser.execute_script("arguments[0].click()", buttons[0])
        wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, cards + " a.product-card__title")) > count)

    rows = []
    for card in browser.find_elements(By.CSS_SELECTOR, cards):
        title = card.find_element(By.CSS_SELECTOR, "a.product-card__title")
        rows.append({
            "name": title.text,
            "url": title.get_attribute("href"),
            "category": category,
            "price": optional_text(card, ".quantity-price-wrapper .price--wrapper:last-child"),
            "rating": optional_text(card, ".mini-rating span"),
        })

pd.DataFrame(rows).to_json("data/raw.json", orient="records", force_ascii=False)
print(f"scraped {len(rows)} product cards with Selenium")
