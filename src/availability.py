from playwright.sync_api import Page
from config.settings import SCREENSHOT_DIR
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def check_availability(page: Page) -> dict:
    """
    Возвращает словарь:
    {
        "available": bool,
        "message": str,
        "url": str,
        "screenshot": str | None
    }
    """
    result = {
        "available": False,
        "message": "",
        "url": page.url,
        "screenshot": None
    }

    no_slots = page.get_by_text("Kein freier Termin verfügbar", exact=True)

    if no_slots.count() > 0:
        result["message"] = "Kein freier Termin verfügbar"
        result["available"] = False
        logger.info("Свободных терминов нет.")
    else:
        result["message"] = "Возможно есть свободные термины!"
        result["available"] = True
        logger.warning("!!! Обнаружены возможные свободные термины !!!")

        # Скриншот только когда термин найден
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = SCREENSHOT_DIR / f"available_{ts}.png"
        try:
            page.screenshot(path=str(path), full_page=True)
            result["screenshot"] = str(path)
            logger.info(f"Скриншот сохранён: {path}")
        except Exception as e:
            logger.error(f"Не удалось сохранить скриншот: {e}")

    return result