"""
糖心官网艺人信息爬虫
爬取 https://tangxinweb.com/artists 所有艺人介绍
输出到 artists.xlsx
"""
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
import pandas as pd
import re
import time


BASE_URL = "https://tangxinweb.com"


def get_all_artist_urls(page):
    """从列表页滚动加载，获取所有艺人详情链接"""
    page.goto(f"{BASE_URL}/artists", wait_until='domcontentloaded', timeout=60000)
    page.wait_for_timeout(5000)

    prev_count = 0
    for _ in range(20):
        page.evaluate("window.scrollBy(0, 800)")
        page.wait_for_timeout(600)
        count = page.evaluate(
            "document.querySelectorAll('a[href*=\"/artists/series/\"]').length"
        )
        if count == prev_count:
            break
        prev_count = count

    page.wait_for_timeout(1500)

    urls = page.evaluate("""
        () => {
            const links = document.querySelectorAll('a[href*="/artists/series/"]');
            const seen = new Set();
            const result = [];
            links.forEach(a => {
                const href = a.href;
                if (!href.includes('/link?') && !seen.has(href)) {
                    seen.add(href);
                    result.push(href);
                }
            });
            return result;
        }
    """)
    return urls


def extract_fields(text, url):
    """从页面文本中提取结构化字段"""
    def find_field(pattern):
        m = re.search(pattern, text)
        return m.group(1).strip() if m else ''

    # 姓名从 URL decode
    name_raw = url.split('/series/')[-1].split('?')[0]
    name = unquote(name_raw)

    height      = find_field(r'身高[：:]\s*([^\n]+)')
    bust        = find_field(r'三围[：:]\s*([^\n]+)')
    fans        = find_field(r'(?<!全球)粉丝[：:]\s*([^\n]+)')
    works       = find_field(r'作品[：:]\s*([^\n]+)')
    global_fans = find_field(r'全球粉丝[：:]\s*([^\n]+)')
    brands      = find_field(r'合作品牌[：:]\s*([^\n]+)')

    # 简介：姓名后到第一个属性字段前的文字
    desc = ''
    if name in text:
        idx = text.find(name)
        after = text[idx + len(name):].strip()
        end = len(after)
        for kw in ['身高', '三围', '粉丝', '作品', '全球粉丝', '合作品牌']:
            ki = after.find(kw)
            if ki != -1 and ki < end:
                end = ki
        desc = after[:end].strip()

    return {
        '姓名': name,
        '简介': desc,
        '身高': height,
        '三围': bust,
        '粉丝数': fans,
        '作品数': works,
        '全球粉丝': global_fans,
        '合作品牌': brands,
        '链接': url
    }


def scrape_artist(page, url):
    """爬取单个艺人详情页"""
    try:
        page.goto(url, wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(3000)
        main_el = page.query_selector('.main_box, .c-request-view, main')
        text = main_el.inner_text() if main_el else page.inner_text('body')
        return extract_fields(text, url)
    except Exception as e:
        print(f"  [错误] {e}")
        return None


def main():
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print("正在获取艺人列表...")
        urls = get_all_artist_urls(page)
        print(f"共找到 {len(urls)} 个艺人\n")

        for i, url in enumerate(urls, 1):
            print(f"[{i}/{len(urls)}] {unquote(url.split('/series/')[-1].split('?')[0])}")
            info = scrape_artist(page, url)
            if info:
                results.append(info)
                print(f"  粉丝: {info['粉丝数']} | 身高: {info['身高']} | 作品: {info['作品数']}")
            time.sleep(0.5)

        browser.close()

    df = pd.DataFrame(results, columns=['姓名', '简介', '身高', '三围', '粉丝数', '作品数', '全球粉丝', '合作品牌', '链接'])
    output = 'artists.xlsx'
    df.to_excel(output, index=False)
    print(f"\n完成！共爬取 {len(results)} 位艺人，已保存到 {output}")


if __name__ == '__main__':
    main()
