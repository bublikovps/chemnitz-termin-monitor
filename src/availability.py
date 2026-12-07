from playwright.sync_api import Page
from config.settings import SCREENSHOT_DIR
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def check_availability(page: Page) -> dict:

    # === ВРЕМЕННО ДЛЯ ТЕСТА ПИСЬМА ===
     result = {
        "available": True,
        "message": "ТЕСТ: симуляция найденного термина",
        "url": page.url,
        "screenshot": None,
        "slots": ["08:55", "10:25"]
       }
     logger.warning("ТЕСТОВЫЙ РЕЖИМ: принудительно available=True")
     return result
     # === КОНЕЦ ТЕСТА ===
    """
    Определяет наличие свободных терминов на странице /suggest.

    Возвращает:
    {
        "available": bool,
        "message": str,
        "url": str,
        "screenshot": str | None,
        "slots": list[str]          # например ["08:55", "10:25"]
    }
    """
    result = {
        "available": False,
        "message": "",
        "url": page.url,
        "screenshot": None,
        "slots": []
    }

    # 1. Самый надёжный негативный сигнал
    if page.get_by_text("Kein freier Termin verfügbar", exact=True).count() > 0:
        result["message"] = "Kein freier Termin verfügbar"
        result["available"] = False
        logger.info("Свободных терминов нет.")
        return result

    # 2. Ищем свободные кнопки времени
    # Свободные слоты = button[type=submit] с классом suggest_btn
    free_buttons = page.locator("button.suggest_btn[type='submit']")
    count = free_buttons.count()

    if count > 0:
        slots = []
        for i in range(count):
            btn = free_buttons.nth(i)
            # Время обычно в title или в тексте кнопки
            time_text = (btn.get_attribute("title") or btn.inner_text() or "").strip()
            if time_text:
                slots.append(time_text)

        # Убираем дубли, сохраняем порядок
        slots = list(dict.fromkeys(slots))

        result["available"] = True
        result["slots"] = slots
        result["message"] = f"Найдено свободных слотов: {len(slots)} → {', '.join(slots[:10])}"
        logger.warning("!!! СВОБОДНЫЕ ТЕРМИНЫ: %s", result["message"])

        # Скриншот только когда есть слоты
        _save_screenshot(page, result, prefix="available")
        return result

    # 3. Неизвестное состояние (ни «нет терминов», ни кнопок submit)
    # Часто бывает, когда страница ещё грузится или разметка чуть другая
    result["message"] = "Неизвестное состояние страницы — нужно проверить вручную"
    result["available"] = False          # по умолчанию считаем, что не уведомляем
    logger.warning("Неизвестное состояние страницы. URL: %s", page.url)

    # Всё равно делаем скриншот, чтобы потом разобраться
    _save_screenshot(page, result, prefix="unknown")
    return result


def _save_screenshot(page: Page, result: dict, prefix: str = "shot"):
    """Сохраняет full-page скриншот и записывает путь в result."""
    try:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = SCREENSHOT_DIR / f"{prefix}_{ts}.png"
        page.screenshot(path=str(path), full_page=True)
        result["screenshot"] = str(path)
        logger.info("Скриншот сохранён: %s", path)
    except Exception as e:
        logger.error("Не удалось сохранить скриншот: %s", e)
