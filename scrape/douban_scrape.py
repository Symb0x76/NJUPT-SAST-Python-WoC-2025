import json
import os
import re
import time
import logging
from os import makedirs
from os.path import exists

import requests
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s: %(message)s')

BASE_URL = 'https://movie.douban.com/top250'
TOTAL_PAGE = 10
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                  'AppleWebKit/537.36 (KHTML, like Gecko) '
                  'Chrome/122.0.0.0 Safari/537.36',
    'Referer': 'https://movie.douban.com/',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'douban_top250')
exists(RESULTS_DIR) or makedirs(RESULTS_DIR)


def scrape_page(url, params=None):
    logging.info('scraping %s...', url)
    try:
        response = requests.get(url, params=params, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            return response.text
        logging.error('get invalid status code %s while scraping %s',
                      response.status_code, url)
    except requests.RequestException:
        logging.error('error occurred while scraping %s', url, exc_info=True)


def scrape_index(page):
    start = (page - 1) * 25
    return scrape_page(BASE_URL, params={'start': start})


def parse_index(html):
    """Parse Douban Top250 page HTML and extract movie info.

    Args:
        html: HTML source of a Douban Top250 listing page.

    Yields:
        dict with keys: rank, title, director, actors, year,
        country, genre, rating, votes, quote, url.
    """
    soup = BeautifulSoup(html, 'lxml')
    items = soup.find_all('div', class_='item')
    if not items:
        return 
    director_pattern = re.compile(r'导演:\s*(.+?)(?:\s+主演:|$)')
    actors_pattern = re.compile(r'主演:\s*(.+)')
    for item in items:
        hd = item.find('div', class_='hd')
        bd = item.find('div', class_='bd')
        pic = item.find('div', class_='pic')

        rank_em = pic.find('em') if pic else None
        rank = rank_em.get_text(strip=True) if rank_em else None

        link = hd.find('a') if hd else None
        url = link['href'] if link else None

        title_span = hd.find('span', class_='title') if hd else None
        title = title_span.get_text(strip=True) if title_span else None

        info_p = bd.find('p') if bd else None
        info_text = info_p.get_text('\n', strip=True) if info_p else ''
        lines = [l.strip() for l in info_text.split('\n') if l.strip()]

        director = actors = year = country = genre = None

        # TODO: add votes and quote fields
        yield {
            'rank': rank, 'title': title, 'director': director,
            'actors': actors, 'year': year, 'country': country,
            'genre': genre, 'rating': rating, 'url': url
        }
