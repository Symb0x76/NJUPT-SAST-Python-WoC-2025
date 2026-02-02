import asyncio
import csv
import logging
import os
import re
import time
import aiohttp
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s: %(message)s')

# Douban Top250 optimized scraper - aiohttp concurrent version

BASE_URL = 'https://movie.douban.com/top250'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                  'AppleWebKit/537.36 (KHTML, like Gecko) '
                  'Chrome/122.0.0.0 Safari/537.36',
    'Referer': 'https://movie.douban.com/',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}
CONCURRENCY = 5  
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
CSV_FILE = os.path.join(DATA_DIR, 'douban_movies_optimized.csv')
CSV_FIELDS = ['rank', 'title', 'director', 'actors', 'year', 'country',
              'genre', 'rating', 'votes', 'quote', 'url']

DIRECTOR_PATTERN = re.compile(r'导演:\s*(.+?)(?:\s+主演:|$)')
ACTORS_PATTERN = re.compile(r'主演:\s*(.+)')


