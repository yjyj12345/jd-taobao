from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.firefox import GeckoDriverManager
import time
import pandas as pd
import random
import logging
from datetime import datetime
import json
import os

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='taobao_crawler.log'
)

# 随机User-Agent列表
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:91.0) Gecko/20100101 Firefox/91.0',
    'Mozilla/5.0 (X11; Linux x86_64; rv:92.0) Gecko/20100101 Firefox/92.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:90.0) Gecko/20100101 Firefox/90.0',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 12_2 like Mac OS X; rv:68.0) Gecko/20100101 Firefox/68.0',
    'Mozilla/5.0 (Android 11; Mobile; rv:89.0) Gecko/89.0 Firefox/89.0'
]

# 淘宝页面元素定位配置
TAOBAO_SELECTORS = {
    "item_container": [
        "div.m-itemlist",  # 主要容器
        "div#mainsrp-itemlist",  # 备选容器
        "div.items"  # 备选容器
    ],
    "item_element": [
        "div.items div.item.J_MouserOnverReq",  # 商品项
        "div.ctx-box.J_MouseEneterLeave.J_IconMoreNew",  # 备选商品项
        "div.row.row-2",  # 备选商品项
        "div.items div.item.J_ItemPicA"  # 备选商品项
    ],
    "title": [
        "div.row.row-2.title a",  # 标题
        "div.row.row-2 h3 a"  # 备选标题
    ],
    "price": [
        "strong",  # 价格
        "div.price.g_price.g_price-highlight strong"  # 备选价格
    ],
    "sales": [
        "div.deal-cnt",  # 销量
        "div.deal-cnt span"  # 备选销量
    ],
    "comment_tab": [
        "//a[contains(text(), '评价')]",  # 评论标签
        "//li[@data-anchor='reviews']",  # 备选评论标签
        "//a[contains(@href, '#J_Reviews')]"  # 备选评论标签
    ],
    "comment_container": [
        "div.rate-grid",  # 评论容器
        "div.feedback-list"  # 备选评论容器
    ],
    "comment_item": [
        "div.rate-item",  # 评论项
        "div.feedback-item"  # 备选评论项
    ],
    "comment_user": [
        "div.from-whom",  # 评论用户
        "div.user-info"  # 备选评论用户
    ],
    "comment_content": [
        "div.rate-content",  # 评论内容
        "div.feedback-content"  # 备选评论内容
    ],
    "comment_date": [
        "div.rate-date",  # 评论日期
        "div.feedback-date"  # 备选评论日期
    ]
}


def initialize_driver():
    """初始化WebDriver并配置选项"""
    options = Options()
    # 保持浏览器可见，便于调试
    # options.add_argument("--headless")

    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(f"user-agent={random.choice(USER_AGENTS)}")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")

    # 禁用图像加载以提高性能
    options.set_preference("permissions.default.image", 2)

    driver = webdriver.Firefox(
        service=Service(GeckoDriverManager().install()),
        options=options
    )

    # 设置隐式等待时间
    driver.implicitly_wait(10)

    return driver


def wait_for_element(driver, selectors, by_type=By.CSS_SELECTOR, timeout=20):
    """
    等待元素加载，尝试多个选择器
    """
    for i, selector in enumerate(selectors):
        try:
            element = WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located((by_type, selector))
            )
            logging.info(f"成功定位元素，使用选择器 {i + 1}/{len(selectors)}: {selector}")
            return element
        except TimeoutException:
            logging.warning(f"选择器 {i + 1}/{len(selectors)} 超时: {selector}")
            continue

    logging.error(f"所有选择器均超时，无法定位元素")
    return None


def find_elements(driver, selectors, by_type=By.CSS_SELECTOR):
    """
    查找元素，尝试多个选择器
    """
    for i, selector in enumerate(selectors):
        try:
            elements = driver.find_elements(by_type, selector)
            if elements:
                logging.info(f"成功找到 {len(elements)} 个元素，使用选择器 {i + 1}/{len(selectors)}: {selector}")
                return elements
        except Exception as e:
            logging.warning(f"选择器 {i + 1}/{len(selectors)} 失败: {selector}, 错误: {e}")
            continue

    logging.warning(f"所有选择器均未能找到元素")
    return []


def get_taobao_products(keyword, max_pages=1):
    """爬取淘宝商品列表"""
    driver = initialize_driver()
    product_list = []

    try:
        for page in range(1, max_pages + 1):
            search_url = f"https://s.taobao.com/search?q={keyword}&s={44 * (page - 1)}"
            logging.info(f"正在爬取第 {page} 页: {search_url}")

            driver.get(search_url)

            # 检查是否需要登录或验证码
            if "login.taobao.com" in driver.current_url:
                logging.warning("检测到登录页面，请手动处理验证码或登录")
                input("请在浏览器中完成登录或验证码验证，然后按Enter继续...")
                driver.refresh()

            # 保存页面源代码用于分析
            with open(f"taobao_page_{page}.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)

            # 等待商品容器加载
            container = wait_for_element(driver, TAOBAO_SELECTORS["item_container"])
            if not container:
                logging.error(f"第 {page} 页未找到商品容器，跳过此页")
                continue

            # 滚动页面触发懒加载
            for i in range(3):
                driver.execute_script(f"window.scrollTo(0, {i * 500});")
                time.sleep(1)

            # 等待商品元素加载
            items = find_elements(driver, TAOBAO_SELECTORS["item_element"])

            if not items:
                logging.warning(f"第 {page} 页未找到商品元素")
                # 手动干预点
                input(f"第 {page} 页未找到商品元素，请检查浏览器窗口并按Enter继续...")
                continue

            # 提取商品信息
            for i, item in enumerate(items):
                try:
                    title_elem = find_elements(item, TAOBAO_SELECTORS["title"])
                    title = title_elem[0].text.strip() if title_elem else "未找到标题"
                except Exception as e:
                    title = "未找到标题"
                    logging.error(f"提取标题失败: {e}")

                try:
                    price_elem = find_elements(item, TAOBAO_SELECTORS["price"])
                    price = price_elem[0].text.strip() if price_elem else "未找到价格"
                except Exception as e:
                    price = "未找到价格"
                    logging.error(f"提取价格失败: {e}")

                try:
                    sales_elem = find_elements(item, TAOBAO_SELECTORS["sales"])
                    sales = sales_elem[0].text.strip() if sales_elem else "未找到销量"
                except Exception as e:
                    sales = "未找到销量"
                    logging.error(f"提取销量失败: {e}")

                try:
                    link_elem = find_elements(item, TAOBAO_SELECTORS["title"])
                    link = link_elem[0].get_attribute("href") if link_elem else "未找到链接"
                except Exception as e:
                    link = "未找到链接"
                    logging.error(f"提取链接失败: {e}")

                product_list.append({
                    "标题": title,
                    "价格": price,
                    "销量": sales,
                    "商品链接": link,
                    "爬取时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "页码": page,
                    "序号": i + 1
                })

                logging.info(f"成功提取商品: {title[:20]}...")

                # 随机延迟
                time.sleep(random.uniform(0.5, 1.2))

            # 随机延迟
            time.sleep(random.uniform(5, 10))

    except Exception as e:
        logging.error(f"爬取商品列表时发生错误: {e}", exc_info=True)
    finally:
        driver.quit()

    return product_list


def get_taobao_comments(product_url):
    """爬取淘宝商品评论"""
    driver = initialize_driver()
    comment_list = []

    try:
        logging.info(f"正在爬取评论: {product_url[:50]}...")
        driver.get(product_url)

        # 检查是否需要登录或验证码
        if "login.taobao.com" in driver.current_url:
            logging.warning("检测到登录页面，请手动处理验证码或登录")
            input("请在浏览器中完成登录或验证码验证，然后按Enter继续...")
            driver.refresh()

        # 等待页面加载
        time.sleep(random.uniform(5, 8))

        try:
            # 尝试切换到评论页面
            comment_tab = wait_for_element(driver, TAOBAO_SELECTORS["comment_tab"], By.XPATH)
            if comment_tab:
                comment_tab.click()
                logging.info("成功切换到评论页面")
            else:
                logging.warning("未找到评论页面入口，尝试直接提取评论")

            # 等待评论加载
            time.sleep(random.uniform(3, 5))

            # 滚动页面加载更多评论
            last_height = driver.execute_script("return document.body.scrollHeight")
            scroll_count = 0

            while scroll_count < 3:  # 最多滚动3次
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(random.uniform(2, 4))

                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break

                last_height = new_height
                scroll_count += 1

            # 提取评论
            comment_elements = find_elements(driver, TAOBAO_SELECTORS["comment_item"])

            logging.info(f"找到 {len(comment_elements)} 条评论")

            for comment in comment_elements:
                try:
                    user_elem = find_elements(comment, TAOBAO_SELECTORS["comment_user"])
                    user = user_elem[0].text.strip() if user_elem else "未知用户"

                    content_elem = find_elements(comment, TAOBAO_SELECTORS["comment_content"])
                    content = content_elem[0].text.strip() if content_elem else "无评论内容"

                    date_elem = find_elements(comment, TAOBAO_SELECTORS["comment_date"])
                    date = date_elem[0].text.strip() if date_elem else "未知日期"

                    comment_list.append({
                        "用户昵称": user,
                        "评论": content,
                        "评论日期": date,
                        "商品链接": product_url,
                        "爬取时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })

                except Exception as e:
                    logging.error(f"提取评论失败: {e}")
                    continue

        except Exception as e:
            logging.error(f"处理评论页面时发生错误: {e}")

    except Exception as e:
        logging.error(f"爬取评论时发生错误: {e}")
    finally:
        driver.quit()

    return comment_list


def main():
    """主函数"""
    try:
        keyword = "MIX鲜果蜂蜜水"
        logging.info(f"开始爬取商品: {keyword}")

        products = get_taobao_products(keyword, max_pages=1)

        if not products:
            logging.warning("未爬取到任何商品，程序退出")
            print("未爬取到任何商品，请检查日志文件获取详细信息")
            print("提示：浏览器窗口会显示淘宝搜索页面，请手动检查页面是否正常加载或出现验证码")
            return

        product_df = pd.DataFrame(products)
        product_df.to_csv("taobao_products.csv", index=False, encoding="utf-8-sig")
        print(f"成功爬取 {len(products)} 件商品数据！")
        logging.info(f"已保存 {len(products)} 件商品到 taobao_products.csv")

        # 爬取评论
        print("开始爬取商品评论...")
        all_comments = []

        # 限制爬取的商品数量，避免耗时过长
        max_products_to_crawl = min(5, len(products))
        logging.info(f"将爬取 {max_products_to_crawl} 个商品的评论")

        for i, product in enumerate(products[:max_products_to_crawl]):
            print(f"\n正在爬取商品 {i + 1}/{max_products_to_crawl}: {product['标题'][:30]}...")
            comments = get_taobao_comments(product["商品链接"])
            all_comments.extend(comments)

            print(f"成功获取 {len(comments)} 条评论")
            logging.info(f"商品 {i + 1}/{max_products_to_crawl} 已获取 {len(comments)} 条评论")

            # 爬取间隔，避免频繁请求
            wait_time = random.uniform(8, 15)
            print(f"等待 {wait_time:.1f} 秒后继续...")
            time.sleep(wait_time)

        # 保存评论数据
        if all_comments:
            comment_df = pd.DataFrame(all_comments)
            comment_df.to_csv("taobao_comments.csv", index=False, encoding="utf-8-sig")
            print(f"\n成功爬取 {len(all_comments)} 条评论！")
            logging.info(f"已保存 {len(all_comments)} 条评论到 taobao_comments.csv")
        else:
            print("未爬取到任何评论")
            logging.warning("未爬取到任何评论")

    except Exception as e:
        print(f"程序运行出错: {e}")
        logging.error(f"主程序错误: {e}", exc_info=True)


if __name__ == "__main__":
    main()