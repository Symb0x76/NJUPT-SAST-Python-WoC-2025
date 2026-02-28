import time
import json
import os
import csv
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

COOKIE_FILE = "jd_cookies_selenium.json"


def find_edge_driver():
    import shutil

    if shutil.which("msedgedriver"):
        return shutil.which("msedgedriver")

    common_paths = [
        r"C:\Windows\System32\msedgedriver.exe",
        os.path.join(os.path.dirname(__file__), "msedgedriver.exe"),
        os.path.join(os.path.expanduser("~"), "Downloads", "msedgedriver.exe"),
    ]

    for path in common_paths:
        if os.path.exists(path):
            return path

    print("\n" + "=" * 60)
    print("未找到 msedgedriver.exe")
    print("下载地址: https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/")
    print("下载后放到脚本同目录")
    print("=" * 60)
    input("完成后按回车继续...")
    return find_edge_driver()


def create_driver():
    edge_options = Options()
    edge_options.add_argument("--start-maximized")
    edge_options.add_argument("--disable-blink-features=AutomationControlled")
    edge_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    edge_options.add_experimental_option("useAutomationExtension", False)

    driver_path = find_edge_driver()
    service = Service(driver_path) if driver_path else Service()
    driver = webdriver.Edge(service=service, options=edge_options)

    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});"
    })
    return driver


def save_cookies(driver):
    cookies = driver.get_cookies()
    with open(COOKIE_FILE, "w", encoding="utf-8") as f:
        json.dump(cookies, f, ensure_ascii=False, indent=2)
    print(f"Cookie已保存到 {COOKIE_FILE}")


def load_cookies(driver):
    if not os.path.exists(COOKIE_FILE):
        return False
    try:
        with open(COOKIE_FILE, "r", encoding="utf-8") as f:
            cookies = json.load(f)
        driver.get("https://www.jd.com")
        time.sleep(2)
        for cookie in cookies:
            for key in ["sameSite", "expiry", "httpOnly", "secure"]:
                cookie.pop(key, None)
            try:
                driver.add_cookie(cookie)
            except:
                pass
        print("Cookie加载成功")
        return True
    except Exception as e:
        print(f"Cookie加载失败: {e}")
        return False


def login_jd(driver):
    driver.get("https://passport.jd.com/new/login.aspx")
    print("\n" + "=" * 50)
    print("请在浏览器中手动登录京东")
    print("=" * 50)

    while True:
        time.sleep(2)
        current_url = driver.current_url
        if "passport.jd.com" not in current_url:
            print("登录成功")
            break
        try:
            driver.find_element(By.CLASS_NAME, "nickname")
            print("登录成功")
            break
        except:
            pass

    save_cookies(driver)
    return True


def check_login(driver):
    driver.get("https://www.jd.com")
    time.sleep(3)
    try:
        element = driver.find_element(By.CSS_SELECTOR, ".nickname, .link-user")
        if element:
            print("当前已登录")
            return True
    except:
        pass
    return "请登录" not in driver.page_source


def extract_product_info(item, driver):
    try:
        product_data = driver.execute_script('''
            const element = arguments[0];
            const data = {
                name: '',
                price: '',
                shop: '',
                comment: '',
                link: '',
                sku: ''
            };

            let nameEl = element.querySelector('[class*="_text_"][class*="g56m"]');
            if (!nameEl) nameEl = element.querySelector('span[title]');
            if (nameEl) {
                data.name = nameEl.getAttribute('title') || nameEl.innerText.trim();
                data.name = data.name.replace(/<[^>]+>/g, '');
            }

            let priceEl = element.querySelector('[class*="_price_"]');
            if (priceEl) {
                data.price = priceEl.innerText.replace(/[¥￥]/g, '').trim();
            }

            let shopEl = element.querySelector('[class*="_name_"][class*="b6zo3"]');
            if (!shopEl) shopEl = element.querySelector('[class*="_shopFloor_"] span');
            if (shopEl) {
                data.shop = shopEl.innerText.trim();
            }

            let commentEl = element.querySelector('[class*="_goods_volume_"]');
            if (commentEl) {
                data.comment = commentEl.getAttribute('title') || commentEl.innerText.trim();
            }

            data.sku = element.getAttribute('data-sku') || '';

            if (data.sku) {
                data.link = 'https://item.jd.com/' + data.sku + '.html';
            }

            return data;
        ''', item)

        return product_data
    except:
        return None


def build_jd_page_url(base_url, target_page):
    parsed = urlparse(base_url)
    params = parse_qs(parsed.query, keep_blank_values=True)
    s_value = (target_page - 1) * 30 + 1
    params['s'] = [str(s_value)]
    params['page'] = [str(target_page)]
    new_query = urlencode(params, doseq=True)
    new_parsed = parsed._replace(query=new_query)
    return urlunparse(new_parsed)


def go_to_next_page(driver, page_num, max_pages):
    if page_num >= max_pages:
        return False

    print(f"\n准备翻到第 {page_num + 1} 页...")

    try:
        success = driver.execute_script("""
            let nextBtn = document.querySelector('[class*="_pagination_next"]');
            if (!nextBtn) {
                const divs = document.querySelectorAll('div');
                for (let div of divs) {
                    if (div.innerText === '下一页' && div.children.length === 0) {
                        nextBtn = div;
                        break;
                    }
                }
            }
            if (nextBtn) {
                nextBtn.scrollIntoView({block: 'center'});
                nextBtn.click();
                return true;
            }
            return false;
        """)

        if success:
            print("点击下一页成功")
            time.sleep(5)
            return True
    except Exception as e:
        print(f"点击失败: {e}")

    try:
        print("使用URL跳转...")
        new_url = build_jd_page_url(driver.current_url, page_num + 1)
        driver.get(new_url)
        print("URL跳转成功")
        time.sleep(5)
        return True
    except Exception as e:
        print(f"URL跳转失败: {e}")

    return False


def search_and_crawl(driver, keyword, max_pages=3):
    all_products = []

    print("访问京东首页...")
    driver.get("https://www.jd.com")
    time.sleep(3)

    try:
        print(f"搜索关键词: {keyword}")
        search_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "key"))
        )
        search_input.clear()
        search_input.send_keys(keyword)
        search_input.send_keys(Keys.ENTER)

        print("等待页面跳转...")
        time.sleep(5)

    except Exception as e:
        print(f"搜索失败: {e}")
        return all_products

    for page_num in range(1, max_pages + 1):
        print(f"\n{'=' * 60}")
        print(f"正在爬取第 {page_num} 页")
        print(f"{'=' * 60}")
        print(f"当前URL: {driver.current_url[:80]}...")

        print("滚动页面加载商品...")
        for i in range(8):
            driver.execute_script(f"window.scrollTo(0, {(i + 1) * 600});")
            time.sleep(0.6)
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(2)

        print("检查商品元素...")
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-sku]"))
            )
            print("商品元素已加载")
        except:
            print("商品元素加载超时")

        time.sleep(2)

        items_count = driver.execute_script('return document.querySelectorAll("[data-sku]").length;')
        print(f"检测到 {items_count} 个商品元素")

        if items_count == 0:
            print("未找到商品，跳过本页")
            continue

        items = driver.find_elements(By.CSS_SELECTOR, "[data-sku]")

        print(f"开始提取商品信息...")
        page_count = 0

        for idx, item in enumerate(items):
            if idx % 10 == 0 and idx > 0:
                print(f"    进度: {idx}/{len(items)}")

            product_data = extract_product_info(item, driver)

            if product_data and product_data.get('name'):
                product = {
                    "搜索关键词": keyword,
                    "页码": page_num,
                    "商品名称": product_data['name'],
                    "价格": product_data['price'],
                    "店铺": product_data['shop'],
                    "评论数": product_data['comment'],
                    "SKU": product_data['sku'],
                    "链接": product_data['link'],
                }
                all_products.append(product)
                page_count += 1

                if page_count <= 3:
                    print(f"    [{page_count}] {product['商品名称'][:40]}... ¥{product['价格']}")

        print(f"\n{'━' * 60}")
        print(f"本页成功爬取 {page_count} 条数据")
        print(f"累计已爬取 {len(all_products)} 条数据")
        print(f"{'━' * 60}")

        if page_num < max_pages:
            if not go_to_next_page(driver, page_num, max_pages):
                print("翻页失败，停止爬取")
                break

        time.sleep(2)

    return all_products


def save_to_csv(products, filename="selenium_jd_products.csv"):
    if not products:
        print("\n没有数据可保存")
        return

    keys = ["搜索关键词", "页码", "商品名称", "价格", "店铺", "评论数", "SKU", "链接"]
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(products)

    print(f"\n{'=' * 60}")
    print(f"数据已保存到: {filename}")
    print(f"共 {len(products)} 条数据")
    print(f"{'=' * 60}")


def main():
    print("=" * 60)
    print("   方案1: Selenium + Edge 爬取京东商品")
    print("=" * 60)

    driver = create_driver()

    try:
        cookie_loaded = load_cookies(driver)

        if cookie_loaded:
            if not check_login(driver):
                print("Cookie已失效，需要重新登录")
                login_jd(driver)
        else:
            print("没有找到Cookie文件，需要登录")
            login_jd(driver)

        keyword = input("\n请输入要搜索的商品关键词（如：手机）：").strip() or "手机"
        max_pages = input("请输入要爬取的页数（默认3页）：").strip()
        max_pages = int(max_pages) if max_pages.isdigit() else 3

        print(f"\n开始爬取: {keyword}，共 {max_pages} 页\n")

        products = search_and_crawl(driver, keyword, max_pages)
        save_to_csv(products)

        if products:
            print(f"\n爬取完成")
            print(f"   关键词: {keyword}")
            print(f"   页数: {max_pages}")
            print(f"   数据量: {len(products)} 条")
        else:
            print("\n没有爬取到数据")

    except KeyboardInterrupt:
        print("\n\n用户中断爬取")
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        input("\n\n按回车键关闭浏览器...")
        driver.quit()


if __name__ == "__main__":
    main()