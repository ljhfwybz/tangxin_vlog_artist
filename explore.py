from playwright.sync_api import sync_playwright
import json

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto('https://tangxinweb.com/artists', wait_until='domcontentloaded', timeout=60000)
    page.wait_for_timeout(8000)

    # 提取所有艺人链接
    artists = page.evaluate("""
        () => {
            const cards = document.querySelectorAll('a[href*="/artists/"]');
            return Array.from(cards).map(a => ({
                href: a.href,
                text: a.innerText.trim().substring(0, 100)
            }));
        }
    """)
    print(json.dumps(artists[:30], ensure_ascii=False, indent=2))

    # 看看页面里有哪些class包含artist
    classes = page.evaluate("""
        () => {
            const all = document.querySelectorAll('[class*="artist"]');
            return Array.from(all).slice(0, 10).map(el => ({
                tag: el.tagName,
                cls: el.className,
                html: el.outerHTML.substring(0, 300)
            }));
        }
    """)
    print("\\n=== artist classes ===")
    print(json.dumps(classes, ensure_ascii=False, indent=2))

    browser.close()
