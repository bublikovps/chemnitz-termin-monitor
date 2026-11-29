from playwright.sync_api import Page, expect, TimeoutError as PlaywrightTimeout
from config.settings import URL, SERVICE_PLUS_BUTTON, SERVICE_INPUT, TIMEOUT
import logging

logger = logging.getLogger(__name__)


class ChemnitzPortal:
    def __init__(self, page: Page):
        self.page = page

    def open_start(self):
        logger.info("Открываем стартовую страницу...")
        self.page.goto(URL, wait_until="domcontentloaded", timeout=TIMEOUT)
        self.page.wait_for_selector('button:has-text("Fahrerlaubnisbehörde")', timeout=TIMEOUT)

    def select_fahrerlaubnisbehoerde(self):
        logger.info("Выбираем Fahrerlaubnisbehörde...")
        self.page.get_by_role("button", name="Fahrerlaubnisbehörde").click()
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_selector(SERVICE_PLUS_BUTTON, timeout=TIMEOUT)

    def select_ukrainian_license(self):
        logger.info("Выбираем Umschreibung einer ukrainischen Fahrerlaubnis...")
        self.page.locator(SERVICE_PLUS_BUTTON).click()
        expect(self.page.locator(SERVICE_INPUT)).to_have_value("1", timeout=7000)

    def go_to_location(self):
        logger.info("Переходим к выбору Standort...")
        with self.page.expect_navigation(wait_until="domcontentloaded", timeout=TIMEOUT):
            self.page.locator("#WeiterButton").click()

    def confirm_location(self):
        logger.info("Подтверждаем Standort...")
        with self.page.expect_navigation(wait_until="domcontentloaded", timeout=TIMEOUT):
            self.page.locator("#WeiterButton").click()
        # Даём странице suggest немного прогрузиться
        self.page.wait_for_timeout(1500)

    def run_full_flow(self) -> str:
        """Выполняет весь путь до страницы suggest. Возвращает финальный URL."""
        try:
            self.open_start()
            self.select_fahrerlaubnisbehoerde()
            self.select_ukrainian_license()
            self.go_to_location()
            self.confirm_location()
            return self.page.url
        except PlaywrightTimeout as e:
            logger.error(f"Таймаут при навигации: {e}")
            raise
        except Exception as e:
            logger.error(f"Ошибка в процессе навигации: {e}")
            raise