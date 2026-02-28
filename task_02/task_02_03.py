import time
import csv
import os
from DrissionPage import ChromiumPage, ChromiumOptions
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse


def create_page():
    co = ChromiumOptions()

    # 手动指定Edge浏览器路径
    co.set_browser_path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

    user_data_dir = os.path.join(os.path.dirname(__file__), "edge_user_data")
    co.set_user_data_path(user_data_dir)
    co.set_argument("--start-maximized")
    co.set_argument("--disable-blink-features=AutomationControlled")
    return ChromiumPage(co)


def check_and_login(page):
    page.get("https://www.jd.com")
    time.sleep(3)

    if "请登录" in page.html:
        page.get("https://passport.jd.com/new/login.aspx")
        print("\n请登录京东")

        while True:
            time.sleep(2)
            if "passport.jd.com" not in page.url:
                break
            try:
                if page.ele(".nickname", timeout=1):
                    break
            except:
                pass
        time.sleep(2)


def extract_product_info(item):
    try:
        product = {}

        try:
            name_el = item.ele("css:span[title]", timeout=0.3)
            product["商品名称"] = (name_el.attr("title") or name_el.text) if name_el else ""
            if not product["商品名称"]:
                name_el = item.ele("css:[class*='_text_']", timeout=0.3)
                product["商品名称"] = name_el.text if name_el else ""
        except:
            product["商品名称"] = ""

        try:
            price_el = item.ele("css:[class*='_price_']", timeout=0.3)
            product["价格"] = price_el.text.replace("¥", "").strip() if price_el else ""
        except:
            product["价格"] = ""

        try:
            shop_el = item.ele("css:[class*='_name_'][class*='b6zo3']", timeout=0.3)
            if not shop_el:
                shop_el = item.ele("css:[class*='_shopFloor_'] span", timeout=0.3)
            product["店铺"] = shop_el.text if shop_el else ""
        except:
            product["店铺"] = ""

        try:
            comment_el = item.ele("css:[class*='_goods_volume_']", timeout=0.3)
            product["评论数"] = (comment_el.attr("title") or comment_el.text) if comment_el else ""
        except:
            product["评论数"] = ""

        try:
            sku = item.attr("data-sku")
            product["SKU"] = sku if sku else ""
            product["链接"] = f"https://item.jd.com/{sku}.html" if sku else ""
        except:
            product["SKU"] = ""
            product["链接"] = ""

        return product
    except:
        return None


def build_jd_page_url(base_url, target_page):
    parsed = urlparse(base_url)
    params = parse_qs(parsed.query, keep_blank_values=True)
    s_value = (target_page - 1) * 30 + 1
    params['s'] = [str(s_value)]
    params['page'] = [str(target_page)]
    new_query = urlencode(params, doseq=True)
    return urlunparse(parsed._replace(query=new_query))


def go_to_next_page(page, page_num, max_pages):
    if page_num >= max_pages:
        return False

    try:
        next_btn = page.ele("text=下一页", timeout=3)
        if next_btn:
            next_btn.scroll.to_see()
            time.sleep(0.5)
            next_btn.click()
            time.sleep(5)
            return True
    except:
        pass

    try:
        success = page.run_js("""
            let btn = document.querySelector('[class*="_pagination_next"]');
            if (!btn) {
                for (let div of document.querySelectorAll('div')) {
                    if (div.innerText === '下一页' && div.children.length === 0) {
                        btn = div; break;
                    }
                }
            }
            if (btn) { btn.scrollIntoView({block: 'center'}); btn.click(); return true; }
            return false;
        """)
        if success:
            time.sleep(5)
            return True
    except:
        pass

    try:
        new_url = build_jd_page_url(page.url, page_num + 1)
        page.get(new_url)
        time.sleep(5)
        return True
    except:
        return False


def search_and_crawl(page, keyword, max_pages=3):
    all_products = []

    page.get("https://www.jd.com")
    time.sleep(3)

    try:
        search_box = page.ele("#key")
        search_box.clear()
        search_box.input(keyword)
        search_box.input("\n")
        time.sleep(5)
    except Exception as e:
        print(f"搜索失败: {e}")
        return all_products

    for page_num in range(1, max_pages + 1):
        print(f"\n第 {page_num} 页")

        for i in range(8):
            page.scroll.to_location(0, (i + 1) * 600)
            time.sleep(0.6)
        page.scroll.to_top()
        time.sleep(2)

        try:
            page.ele("css:[data-sku]", timeout=15)
        except:
            pass

        time.sleep(2)

        items = page.eles("css:[data-sku]")
        print(f"找到 {len(items)} 个商品")

        if len(items) == 0:
            continue

        page_count = 0
        for item in items:
            product_data = extract_product_info(item)

            if product_data and product_data.get('商品名称'):
                product_data["搜索关键词"] = keyword
                product_data["页码"] = page_num
                all_products.append(product_data)
                page_count += 1

        print(f"本页爬取 {page_count} 条，累计 {len(all_products)} 条")

        if page_num < max_pages:
            if not go_to_next_page(page, page_num, max_pages):
                break

        time.sleep(2)

    return all_products


def save_to_csv(products, filename="drissionpage_jd_products.csv"):
    if not products:
        print("没有数据")
        return

    keys = ["搜索关键词", "页码", "商品名称", "价格", "店铺", "评论数", "SKU", "链接"]
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(products)

    print(f"\n已保存到 {filename}，共 {len(products)} 条")


def main():
    print("方案3: DrissionPage爬取京东")

    page = create_page()

    try:
        check_and_login(page)

        keyword = input("\n搜索关键词: ").strip() or "手机"
        max_pages = input("爬取页数(默认3): ").strip()
        max_pages = int(max_pages) if max_pages.isdigit() else 3

        products = search_and_crawl(page, keyword, max_pages)
        save_to_csv(products)

    except KeyboardInterrupt:
        print("\n用户中断")
    except Exception as e:
        print(f"\n错误: {e}")
    finally:
        input("\n按回车关闭浏览器...")
        page.quit()


if __name__ == "__main__":
    main()