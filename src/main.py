import logging
from logging.handlers import RotatingFileHandler
import time

from config.settings import LOG_DIR, MAX_RETRIES
from src.browser import create_browser, close_browser
from src.chemnitz_portal import ChemnitzPortal
from src.availability import check_availability
from src.notifier import notify
from src.storage import init_db, get_last_status, save_check


def setup_logging():
    log_file = LOG_DIR / "monitor.log"
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler = RotatingFileHandler(log_file, maxBytes=2_000_000, backupCount=5, encoding="utf-8")
    file_handler.setFormatter(formatter)
    console = logging.StreamHandler()
    console.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    if not root.handlers:
        root.addHandler(file_handler)
        root.addHandler(console)


def run_once() -> dict | None:
    """Одна проверка. Возвращает result или None при полной неудаче."""
    logger = logging.getLogger(__name__)
    init_db()

    last = get_last_status()
    p = browser = page = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info("Попытка %s/%s", attempt, MAX_RETRIES)
            p, browser, page = create_browser()
            portal = ChemnitzPortal(page)
            final_url = portal.run_full_flow()
            logger.info("Финальный URL: %s", final_url)

            result = check_availability(page)

            # Дедупликация: письмо только при переходе False → True
            should_notify = result["available"] and (last is not True)

            if should_notify:
                notify(result)
                save_check(result["available"], result["message"], result["url"], notified=True)
            else:
                # просто логируем
                if result["available"]:
                    logger.info("Термин всё ещё доступен, повторное уведомление не отправляем")
                notify(result)  # консольный вывод всё равно
                save_check(result["available"], result["message"], result["url"], notified=False)

            return result

        except Exception as e:
            logger.exception("Ошибка на попытке %s: %s", attempt, e)
            if attempt < MAX_RETRIES:
                time.sleep(5 * attempt)
        finally:
            if p and browser:
                close_browser(p, browser)
                p = browser = page = None

    logger.error("Все %s попытки провалились", MAX_RETRIES)
    return None


def main():
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("=== Запуск проверки терминов Chemnitz ===")
    run_once()
    logger.info("Проверка завершена\n")


if __name__ == "__main__":
    main()