from playwright.sync_api import sync_playwright
import json, re

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    # 先看艺人列表页，提取所有艺人卡片
    page.goto('https://tangxinweb.com/artists', wait_until='domcontentloaded', timeout=60000)
    page.wait_for_timeout(8000)

    cards = page.evaluate("""
        () => {
            const cards = document.querySelectorAll('.creator-artists-card a, .c-artists-popular a, .c-artists-toppopular a');
            const seen = new Set();
            const result = [];
            cards.forEach(a => {
                const href = a.href;
                if (href.includes('/artists/series/') && !seen.has(href)) {
                    seen.add(href);
                    result.push({ href, text: a.innerText.trim() });
                }
            });
            return result;
        }
    """)
    print(f"找到 {len(cards)} 个艺人卡片")
    print(json.dumps(cards[:5], ensure_ascii=False, indent=2))

    # 看一个艺人详情页
    if cards:
        detail_url = cards[0]['href']
        print(f"\n访问详情页: {detail_url}")
        page.goto(detail_url, wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(5000)

        detail = page.evaluate("""
            () => {
                return {
                    title: document.title,
                    bodyText: document.body.innerText.substring(0, 1000),
                    allClasses: Array.from(document.querySelectorAll('[class]'))
                        .map(el => el.className)
                        .filter(c => c && !c.includes('data-v'))
                        .slice(0, 30)
                }
            }
        """)
        print(json.dumps(detail, ensure_ascii=False, indent=2))

    browser.close()
