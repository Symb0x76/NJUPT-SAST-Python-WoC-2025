import csv
import logging
import os
import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s: %(message)s')

# Dangdang bestseller books - Selenium headless scraper

BASE_URL = 'http://bang.dangdang.com/books/bestsellers/01.00.00.00.00.00-recent7-0-0-1-{}'
MAX_PAGES = 5
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
CSV_FILE = os.path.join(DATA_DIR, 'dangdang_selenium.csv')
CSV_FIELDS = ['rank', 'title', 'author', 'publisher', 'date',
              'price', 'original_price', 'discount', 'comments',
              'recommendation', 'url']


def _safe_float(text):
    try:
        return float(text) if text else 0.0
    except ValueError:
        return 0.0


def _safe_text(element, css, attr=None):
    try:
        el = element.find_element(By.CSS_SELECTOR, css)
        if attr:
            return el.get_attribute(attr) or el.text.strip()
        return el.text.strip()
    except Exception:
        return ''


def get_browser():
    opts = Options()
    opts.add_argument('--headless')
    opts.add_argument('--blink-settings=imagesEnabled=false')
    opts.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 Chrome/122.0.0.0')
    opts.page_load_strategy = 'eager'
    browser = webdriver.Chrome(options=opts)
    browser.implicitly_wait(5)
    return browser


def scrape_index(browser, page):
    url = BASE_URL.format(page)
    logging.info('scraping %s...', url)
    browser.get(url)


def parse_index(browser):
    items = browser.find_elements(By.CSS_SELECTOR, 'ul.bang_list li')


def parse_index(browser):
    items = browser.find_elements(By.CSS_SELECTOR, 'ul.bang_list li')
    if not items:
        return

    for li in items:
        try:
            # rank
            rank_text = _safe_text(li, 'div[class^=list_num]')
            rank = int(re.sub(r'\D', '', rank_text) or 0)

            # title and link
            title = _safe_text(li, 'div.name a', attr='title')
            url = _safe_text(li, 'div.name a', attr='href')

            # TODO: add publisher, rating, price
            yield {'rank': rank, 'title': title, 'url': url}
        except Exception:
            continue
