import logging
import requests
from config.settings import (
    BREVO_API_KEY, BREVO_SENDER_EMAIL, BREVO_SENDER_NAME, BREVO_TO_EMAIL
)

logger = logging.getLogger(__name__)


def notify(result: dict, force: bool = False):
    """
    force=True — отправить даже если статус не изменился (для теста).
    """
    available = result["available"]

    print("\n" + "=" * 55)
    if available:
        print("!!! СВОБОДНЫЙ ТЕРМИН НАЙДЕН !!!")
        print(result["message"])
        if result.get("screenshot"):
            print(f"Скриншот: {result['screenshot']}")
    else:
        print("Свободных терминов нет.")
        print(result["message"])
    print(f"URL: {result['url']}")
    print("=" * 55 + "\n")

    if available:
        logger.warning("AVAILABLE: %s | %s", result["message"], result["url"])
        _send_brevo(result)
    else:
        logger.info("NO SLOTS: %s", result["url"])


def _send_brevo(result: dict):
    if not (BREVO_API_KEY and BREVO_SENDER_EMAIL and BREVO_TO_EMAIL):
        logger.info("Brevo не настроен — письмо не отправлено")
        return

    subject = "Chemnitz: появился свободный Termin!"
    html = f"""
    <h2>Свободный термин найден</h2>
    <p><b>{result['message']}</b></p>
    <p>URL: <a href="{result['url']}">{result['url']}</a></p>
    <p>Проверьте страницу как можно быстрее и запишитесь вручную.</p>
    """

    payload = {
        "sender": {"name": BREVO_SENDER_NAME, "email": BREVO_SENDER_EMAIL},
        "to": [{"email": BREVO_TO_EMAIL}],
        "subject": subject,
        "htmlContent": html,
    }
    headers = {
        "api-key": BREVO_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    try:
        resp = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            json=payload,
            headers=headers,
            timeout=15,
        )
        if resp.status_code in (200, 201):
            logger.info("Письмо через Brevo успешно отправлено")
        else:
            logger.error("Brevo ошибка %s: %s", resp.status_code, resp.text)
    except Exception as e:
        logger.exception("Не удалось отправить письмо через Brevo: %s", e)