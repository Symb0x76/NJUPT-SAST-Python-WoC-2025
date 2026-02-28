import time
import json
import os
import csv
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

STATE_FILE = "jd_state_playwright.json"


def save_cookies(context):
    state = context.storage_state()
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    print(f"浏览器状态已保存")


def login_jd(playwright):
    browser = playwright.chromium.launch(headless=False, channel="msedge")
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    )
    page = context.new_page()
    page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")

    page.goto("https://passport.jd.com/new/login.aspx")
    print("\n" + "=" * 50)
    print("请手动登录京东（扫码或账号密码）")
    print("=" * 50)

    while True:
        time.sleep(2)
        if "passport.jd.com" not in page.url:
            print("登录成功")
            break

    time.sleep(2)
    save_cookies(context)
    browser.close()


def create_browser(playwright):
    browser = playwright.chromium.launch(headless=False, channel="msedge")

    if os.path.exists(STATE_FILE):
        context = browser.new_context(
            storage_state=STATE_FILE,
            viewport={"width": 1920, "height": 1080},
        )
        print("已加载登录状态")
    else:
        context = browser.new_context(viewport={"width": 1920, "height": 1080})

    return browser, context


def extract_product_info(item, page):
    try:
        product_data = page.evaluate('''(element) => {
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
        }''', item)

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


def go_to_next_page(page, page_num, max_pages):
    if page_num >= max_pages:
        return False

    print(f"\n准备翻到第 {page_num + 1} 页...")

    try:
        success = page.evaluate("""() => {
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
        }""")

        if success:
            print("点击下一页成功")
            time.sleep(5)
            return True
    except Exception as e:
        print(f"点击失败: {e}")

    try:
        print("使用URL跳转...")
        new_url = build_jd_page_url(page.url, page_num + 1)
        page.goto(new_url, wait_until="domcontentloaded")
        print("URL跳转成功")
        time.sleep(5)
        return True
    except Exception as e:
        print(f"URL跳转失败: {e}")

    return False


def search_and_crawl(page, keyword, max_pages=3):
    all_products = []

    print("访问京东首页...")
    page.goto("https://www.jd.com", wait_until="domcontentloaded")
    time.sleep(3)

    try:
        print(f"搜索关键词: {keyword}")
        search_input = page.wait_for_selector("#key", timeout=10000)
        search_input.fill(keyword)
        search_input.press("Enter")
        time.sleep(5)
    except Exception as e:
        print(f"搜索失败: {e}")
        return all_products

    for page_num in range(1, max_pages + 1):
        print(f"\n{'=' * 60}")
        print(f"正在爬取第 {page_num} 页")
        print(f"{'=' * 60}")
        print(f"当前URL: {page.url[:80]}...")

        print("滚动页面加载商品...")
        for i in range(8):
            page.evaluate(f"window.scrollTo(0, {(i + 1) * 600})")
            time.sleep(0.6)
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(2)

        print("检查商品元素...")
        try:
            page.wait_for_selector("[data-sku]", timeout=15000)
            print("商品元素已加载")
        except:
            print("商品元素加载超时")

        time.sleep(2)

        items_count = page.evaluate('document.querySelectorAll("[data-sku]").length')
        print(f"检测到 {items_count} 个商品元素")

        if items_count == 0:
            continue

        items = page.query_selector_all("[data-sku]")

        print(f"开始提取商品信息...")
        page_count = 0

        for idx, item in enumerate(items):
            if idx % 10 == 0 and idx > 0:
                print(f"    进度: {idx}/{len(items)}")

            product_data = extract_product_info(item, page)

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
            if not go_to_next_page(page, page_num, max_pages):
                print("翻页失败，停止爬取")
                break

        time.sleep(2)

    return all_products


def save_to_csv(products, filename="playwright_jd_products.csv"):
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
    print("   方案2: Playwright 爬取京东商品")
    print("=" * 60)

    with sync_playwright() as p:
        if not os.path.exists(STATE_FILE):
            print("首次使用，需要登录")
            login_jd(p)

        browser, context = create_browser(p)
        page = context.new_page()
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")

        try:
            keyword = input("\n请输入搜索关键词（如：手机）：").strip() or "手机"
            max_pages = input("爬取页数（默认3）：").strip()
            max_pages = int(max_pages) if max_pages.isdigit() else 3

            print(f"\n开始爬取: {keyword}，共 {max_pages} 页\n")

            products = search_and_crawl(page, keyword, max_pages)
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
            input("\n\n按回车关闭...")
            browser.close()


if __name__ == "__main__":
    main()