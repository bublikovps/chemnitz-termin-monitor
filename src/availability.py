from playwright.sync_api import Page
from config.settings import SCREENSHOT_DIR
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class UnknownAvailabilityState(Exception):
    """Портал вернул неизвестное состояние страницы."""
    pass


def check_availability(page: Page) -> dict:
    result = {
        "available": False,
        "message": "",
        "url": page.url,
        "screenshot": None,
        "slots": [],
    }

    # ==================================================
    # ВРЕМЕННЫЙ ТЕСТ ОТПРАВКИ EMAIL
    # УДАЛИТЬ ПОСЛЕ УСПЕШНОГО ТЕСТА!
    # ==================================================

    result = {
        "available": True,
        "message": "ТЕСТ: симуляция найденного термина",
        "url": page.url,
        "screenshot": None,
        "slots": ["08:55", "10:25"],
    }

    logger.warning("ТЕСТОВЫЙ РЕЖИМ: принудительно available=True")
    return result

    # ==================================================
    # ОСНОВНАЯ ПРОВЕРКА СТРАНИЦЫ
    # ==================================================

    # 1. Нет свободных терминов
    if page.get_by_text(
        "Kein freier Termin verfügbar",
        exact=True
    ).count() > 0:

        result["message"] = "Kein freier Termin verfügbar"
        result["available"] = False

        logger.info("Свободных терминов нет.")
        return result

    # 2. Ищем свободные кнопки
    free_buttons = page.locator(
        "button.suggest_btn[type='submit']"
    )

    count = free_buttons.count()

    if count > 0:
        slots = []

        for i in range(count):
            btn = free_buttons.nth(i)

            time_text = (
                btn.get_attribute("title")
                or btn.inner_text()
                or ""
            ).strip()

            if time_text:
                slots.append(time_text)

        slots = list(dict.fromkeys(slots))

        result["available"] = True
        result["slots"] = slots
        result["message"] = (
            f"Найдено свободных слотов: {len(slots)} "
            f"→ {', '.join(slots[:10])}"
        )

        logger.warning(
            "!!! СВОБОДНЫЕ ТЕРМИНЫ: %s",
            result["message"]
        )

        _save_screenshot(page, result, prefix="available")
        return result

    # 3. Неизвестное состояние
    result["message"] = (
        "Неизвестное состояние страницы — "
        "нужно проверить вручную"
    )

    result["available"] = False

    logger.warning(
        "Неизвестное состояние страницы. URL: %s",
        page.url
    )

    _save_screenshot(page, result, prefix="unknown")
    return result


def _save_screenshot(
    page: Page,
    result: dict,
    prefix: str = "shot"
) -> None:

    try:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")

        path = SCREENSHOT_DIR / f"{prefix}_{ts}.png"

        page.screenshot(
            path=str(path),
            full_page=True
        )

        result["screenshot"] = str(path)

        logger.info("Скриншот сохранён: %s", path)

    except Exception as e:
        logger.error(
            "Не удалось сохранить скриншот: %s",
            e
        )
