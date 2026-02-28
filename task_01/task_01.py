import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

# 记录开始时间
start_time = time.time()

# 存储电影信息的列表
movies = []

# 用同一个链接
session = requests.Session()
session.headers ={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        # "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 QuarkPC/6.4.5.737"
    }

# 豆瓣 Top250 分页，每页25部，共10页
# javascript:alert(navigator.userAgent)获取浏览器UA
for i in range(0, 250, 25):
    url = f"https://movie.douban.com/top250?start={i}"
    # headers = {
    #     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 QuarkPC/6.4.5.737"
    # }
    response = session.get(url)
    # 换个库,不用html.parser了
    soup = BeautifulSoup(response.text, "lxml")

    # 找到所有电影条目
    items = soup.find_all("div", class_="item")

    for item in items:
        title = item.find("span", class_="title").text
        rating = item.find("span", class_="rating_num").text
        info = item.find("p").text.strip()
        director = info.split("\n")[0].split(" ")[-2]
        year = info.split("\n")[1].strip().split("/")[0].strip()
        movies.append([title, director, rating, year])

    # 1改0.5就快了快一倍(),其他改了跟没改区别不大()
    time.sleep(0.5)

# 转成 DataFrame 并保存
df = pd.DataFrame(movies, columns=["电影名", "导演", "评分", "年份"])
df.to_excel("douban_movies.xlsx", index=False)

end_time = time.time()
print(f"爬取完成！耗时：{end_time - start_time:.2f} 秒")
