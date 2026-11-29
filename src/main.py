
import logging
from logging.handlers import RotatingFileHandler
import time

from config.settings import LOG_DIR, MAX_RETRIES
from src.browser import create_browser, close_browser
from src.chemnitz_portal import ChemnitzPortal
from src.availability import (
    check_availability,
    UnknownAvailabilityState,
)
from src.notifier import print_result, send_email
from src.storage import init_db, get_last_status, save_check


def setup_logging():
    log_file = LOG_DIR / "monitor.log"

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=2_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    console = logging.StreamHandler()
    console.setFormatter(formatter)

    root = logging.getLogger()
    root.setLevel(logging.INFO)

    if not root.handlers:
        root.addHandler(file_handler)
        root.addHandler(console)


def run_once() -> dict | None:
    """Одна проверка портала."""

    logger = logging.getLogger(__name__)

    init_db()
    last_status = get_last_status()

    for attempt in range(1, MAX_RETRIES + 1):
        p = browser = page = None

        try:
            logger.info(
                "Попытка %s/%s",
                attempt,
                MAX_RETRIES,
            )

            p, browser, page = create_browser()

            portal = ChemnitzPortal(page)
            final_url = portal.run_full_flow()

            logger.info("Финальный URL: %s", final_url)

            result = check_availability(page)

            # Результат всегда выводим в консоль.
            print_result(result)

            if result["available"]:
                # Письмо отправляем только при переходе False/None -> True.
                should_notify = last_status is not True

                if should_notify:
                    logger.warning(
                        "Обнаружена доступность — отправляем Email"
                    )

                    email_sent = send_email(result)

                    # При неудачной отправке оставляем старый статус,
                    # чтобы следующая проверка повторила попытку.
                    save_check(
                        result["available"],
                        result["message"],
                        result["url"],
                        notified=email_sent,
                        update_status=email_sent,
                    )
                else:
                    logger.info(
                        "Доступность уже была обнаружена ранее. "
                        "Повторное письмо не отправляем."
                    )

                    save_check(
                        result["available"],
                        result["message"],
                        result["url"],
                        notified=False,
                    )

            else:
                # Переход к состоянию «терминов нет» сбрасывает статус.
                save_check(
                    result["available"],
                    result["message"],
                    result["url"],
                    notified=False,
                )

            return result

        except UnknownAvailabilityState as error:
            # Неизвестное состояние не является доступностью.
            # Не записываем его как False и не отправляем Email.
            logger.error("Неизвестное состояние портала: %s", error)
            return None

        except Exception as error:
            logger.exception(
                "Ошибка на попытке %s: %s",
                attempt,
                error,
            )

            if attempt < MAX_RETRIES:
                time.sleep(5 * attempt)

        finally:
            if p and browser:
                close_browser(p, browser)

    logger.error(
        "Все %s попытки проверки завершились неудачно",
        MAX_RETRIES,
    )

    return None


def main():
    setup_logging()

    logger = logging.getLogger(__name__)
    logger.info("=== Запуск проверки терминов Chemnitz ===")

    run_once()

    logger.info("Проверка завершена\n")


if __name__ == "__main__":
    main()
