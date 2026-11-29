"""
Локальный планировщик без дублирования.
Запуск: python -m src.scheduler_local
"""
import time
import logging
from datetime import datetime

from src.main import setup_logging, run_once

logger = logging.getLogger(__name__)


def get_interval_minutes() -> int:
    """Возвращает нужный интервал в зависимости от текущего часа."""
    hour = datetime.now().hour
    # 5:00–8:59 → каждые 5 минут
    if 5 <= hour < 9:
        return 5
    # Остальное время → каждые 10 минут
    return 10


def main():
    setup_logging()
    logger.info("Локальный планировщик запущен (умное расписание)")

    while True:
        start = time.time()
        try:
            logger.info("Запускаю проверку...")
            run_once()
        except Exception as e:
            logger.exception("Ошибка в job: %s", e)

        interval = get_interval_minutes()
        elapsed = time.time() - start
        sleep_time = max(10, interval * 60 - elapsed)  # минимум 10 сек

        logger.info("Следующая проверка через ~%d минут", interval)
        time.sleep(sleep_time)


if __name__ == "__main__":
    main()