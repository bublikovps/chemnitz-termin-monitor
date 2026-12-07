import logging
import html
import requests

from config.settings import (
    BREVO_API_KEY,
    BREVO_SENDER_EMAIL,
    BREVO_SENDER_NAME,
    BREVO_TO_EMAIL,
)

logger = logging.getLogger(__name__)


def print_result(result: dict):
    """Только вывод результата в консоль."""
    print("\n" + "=" * 55)

    if result.get("available"):
        print("!!! СВОБОДНЫЙ ТЕРМИН НАЙДЕН !!!")
    else:
        print("Свободных терминов нет.")

    print(result.get("message", ""))

    slots = result.get("slots") or []
    if slots:
        print("Свободные времена:", ", ".join(slots))

    if result.get("screenshot"):
        print(f"Скриншот: {result['screenshot']}")

    print(f"URL: {result.get('url', '')}")
    print("=" * 55 + "\n")


def send_email(result: dict) -> bool:
    """Отправляет Email. Возвращает True только при успешной отправке."""

    if not all((BREVO_API_KEY, BREVO_SENDER_EMAIL, BREVO_TO_EMAIL)):
        logger.warning("Brevo не настроен — письмо не отправлено")
        return False

    subject = "Chemnitz: появился свободный Termin!"

    message = html.escape(result.get("message", ""))
    url = html.escape(result.get("url", ""), quote=True)

    # Список времён
    slots = result.get("slots") or []
    if slots:
        slots_html = "<p><b>Свободные времена:</b><br>" + ", ".join(
            html.escape(s) for s in slots
        ) + "</p>"
    else:
        slots_html = ""

    html_content = f"""
    <h2>Свободный термин найден</h2>
    <p><b>{message}</b></p>
    {slots_html}
    <p>URL: <a href="{url}">{url}</a></p>
    <p>Проверьте страницу как можно быстрее и запишитесь вручную.</p>
    """

    # Поддержка нескольких получателей через запятую
    recipients = [
        {"email": email.strip()}
        for email in BREVO_TO_EMAIL.split(",")
        if email.strip()
    ]

    if not recipients:
        logger.warning("Нет получателей для письма")
        return False

    payload = {
        "sender": {
            "name": BREVO_SENDER_NAME,
            "email": BREVO_SENDER_EMAIL,
        },
        "to": recipients,
        "subject": subject,
        "htmlContent": html_content,
    }

    headers = {
        "api-key": BREVO_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    try:
        response = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            json=payload,
            headers=headers,
            timeout=15,
        )

        if response.status_code in (200, 201):
            logger.info("Письмо через Brevo успешно отправлено (%s получателей)", len(recipients))
            return True

        logger.error(
            "Brevo ошибка %s: %s",
            response.status_code,
            response.text,
        )
        return False

    except requests.RequestException:
        logger.exception("Не удалось отправить письмо через Brevo")
        return False
