
from pathlib import Path
from datetime import datetime
import logging

from playwright.sync_api import Page

from config.settings import SCREENSHOT_DIR

logger = logging.getLogger(__name__)


class UnknownAvailabilityState(RuntimeError):
    """Страница не соответствует ни одному известному состоянию."""


def check_availability(page: Page) -> dict:
    """
    Пока достоверно распознаём только отсутствие свободных терминов.

    Положительное состояние добавим после исследования реальной
    страницы с доступными датами.
    """

    if "/suggest" not in page.url:
        raise UnknownAvailabilityState(
            f"Ожидалась страница /suggest, получена: {page.url}"
        )

    headings = page.locator("h1, h2, h3").all_inner_texts()
    normalized_headings = [
        " ".join(text.split()) for text in headings
    ]

    no_slots_heading = "Kein freier Termin verfügbar"

    if no_slots_heading in normalized_headings:
        logger.info("Портал подтвердил: свободных терминов нет.")

        return {
            "available": False,
            "message": no_slots_heading,
            "url": page.url,
            "screenshot": None,
        }

    # Неизвестная страница — сохраняем скриншот для диагностики.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    screenshot_path = Path(SCREENSHOT_DIR) / (
        f"unknown_state_{timestamp}.png"
    )

    try:
        page.screenshot(
            path=str(screenshot_path),
            full_page=True,
        )
    except Exception:
        logger.exception("Не удалось сохранить диагностический скриншот")

    raise UnknownAvailabilityState(
        "Неизвестное состояние страницы. "
        f"Заголовки: {normalized_headings}. "
        f"URL: {page.url}. "
        f"Скриншот: {screenshot_path}"
    )
