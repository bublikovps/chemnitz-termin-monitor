from pathlib import Path
from datetime import datetime
import logging

from playwright.sync_api import Page

from config.settings import SCREENSHOT_DIR

logger = logging.getLogger(__name__)


class UnknownAvailabilityState(RuntimeError):
    """Страница не соответствует ни одному известному состоянию."""


def _get_available_slots(page: Page, limit: int = 10) -> list[dict[str, str]]:
    """Извлекает доступные слоты со страницы выбора времени."""

    slots = []

    day_inputs = page.locator("input[name='day']")
    count = day_inputs.count()

    for index in range(min(count, limit)):
        day_input = day_inputs.nth(index)

        try:
            container = day_input.locator("xpath=ancestor::button[1]")
            time_input = container.locator("input[name='time']").first

            day = day_input.input_value()
            time = time_input.input_value()

            if day and time:
                slots.append(
                    {
                        "day": day,
                        "time": time,
                    }
                )
        except Exception:
            logger.exception("Не удалось прочитать слот #%s", index + 1)

    return slots


def check_availability(page: Page) -> dict:
    """
    Проверяет наличие свободных терминов.

    Известные состояния:
    - терминов нет: заголовок "Kein freier Termin verfügbar";
    - термины есть: на странице есть input[name='day'] и input[name='time'].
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

    day_count = page.locator("input[name='day']").count()
    time_count = page.locator("input[name='time']").count()

    if day_count > 0 and time_count > 0:
        slots = _get_available_slots(page)

        slot_lines = [
            f"{slot['day']} {slot['time']}"
            for slot in slots
        ]

        if slot_lines:
            message = (
                    "Свободные термины найдены. "
                    "Первые доступные слоты: "
                    + "; ".join(slot_lines)
            )
        else:
            message = (
                "Свободные термины найдены, но не удалось извлечь "
                "конкретные даты и время."
            )

        logger.warning(message)

        return {
            "available": True,
            "message": message,
            "url": page.url,
            "screenshot": None,
            "slots": slots,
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