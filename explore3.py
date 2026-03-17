from playwright.sync_api import sync_playwright
import json

# 先搞清楚列表页有多少艺人，以及是否需要滚动/翻页
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto('https://tangxinweb.com/artists', wait_until='domcontentloaded', timeout=60000)
    page.wait_for_timeout(5000)

    # 滚动到底部，触发懒加载
    for i in range(10):
        page.evaluate("window.scrollBy(0, 800)")
        page.wait_for_timeout(800)

    page.wait_for_timeout(2000)

    # 提取所有不重复的艺人链接
    cards = page.evaluate("""
        () => {
            const links = document.querySelectorAll('a[href*="/artists/series/"]');
            const seen = new Set();
            const result = [];
            links.forEach(a => {
                const href = a.href;
                if (!seen.has(href)) {
                    seen.add(href);
                    result.push(href);
                }
            });
            return result;
        }
    """)
    print(f"滚动后找到 {len(cards)} 个艺人链接")
    for c in cards:
        print(c)

    browser.close()
