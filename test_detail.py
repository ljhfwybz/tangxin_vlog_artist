"""测试单个艺人详情页解析"""
from playwright.sync_api import sync_playwright
import re

def extract_fields(text, url):
    def find_field(pattern):
        m = re.search(pattern, text)
        return m.group(1).strip() if m else ''

    # 姓名从 URL 中提取（URL decode）
    from urllib.parse import unquote
    name_raw = url.split('/series/')[-1].split('?')[0]
    name = unquote(name_raw)

    height      = find_field(r'身高[：:]\s*([^\n]+)')
    bust        = find_field(r'三围[：:]\s*([^\n]+)')
    fans        = find_field(r'(?<!全球)粉丝[：:]\s*([^\n]+)')
    works       = find_field(r'作品[：:]\s*([^\n]+)')
    global_fans = find_field(r'全球粉丝[：:]\s*([^\n]+)')
    brands      = find_field(r'合作品牌[：:]\s*([^\n]+)')

    # 简介：姓名后到第一个属性字段前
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
        '姓名': name, '简介': desc, '身高': height, '三围': bust,
        '粉丝数': fans, '作品数': works, '全球粉丝': global_fans,
        '合作品牌': brands
    }

test_urls = [
    'https://tangxinweb.com/artists/series/%E5%B0%8F%E6%AC%A3%E5%A5%88?id=500023',
    'https://tangxinweb.com/artists/series/Nana?id=500001',
    'https://tangxinweb.com/artists/series/%E9%A5%BC%E5%B9%B2%E5%A7%90%E5%A7%90?id=500005',
]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    for url in test_urls:
        page.goto(url, wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(3000)
        main_el = page.query_selector('.main_box, .c-request-view, main')
        text = main_el.inner_text() if main_el else page.inner_text('body')
        info = extract_fields(text, url)
        print(info)
        print()
    browser.close()
