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
