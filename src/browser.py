from playwright.sync_api import sync_playwright
from config.settings import HEADLESS


def create_browser():
    """Возвращает (playwright, browser, page)"""
    p = sync_playwright().start()
    browser = p.chromium.launch(
        headless=HEADLESS,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-dev-shm-usage",
        ]
    )
    context = browser.new_context(
        locale="de-DE",
        viewport={"width": 1280, "height": 900},
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    )
    page = context.new_page()
    return p, browser, page


def close_browser(p, browser):
    try:
        browser.close()
    finally:
        p.stop()