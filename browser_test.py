
from playwright.sync_api import sync_playwright

URL = "https://www-19.stadt-chemnitz.de/"


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(locale="de-DE")

        # Шаг 1: открываем портал
        page.goto(URL, wait_until="domcontentloaded")

        # Шаг 2: выбираем Fahrerlaubnisbehörde
        page.get_by_role(
            "button",
            name="Fahrerlaubnisbehörde"
        ).click()

        page.wait_for_load_state("domcontentloaded")

        # Шаг 3: выбираем украинские права
        page.locator("#button-plus-415").click()

        print("Выбрано услуг:", page.locator("#input-415").input_value())

        # Переходим к выбору Standort
        with page.expect_navigation(wait_until="domcontentloaded"):
            page.locator("#WeiterButton").click()

        print("\nШаг 3:", page.url)

        # Шаг 4: подтверждаем предложенный Standort
        with page.expect_navigation(wait_until="domcontentloaded"):
            page.locator("#WeiterButton").click()

        page.wait_for_timeout(1500)

        print("\nШаг 4:", page.url)
        print("\n--- РЕЗУЛЬТАТ ПОИСКА ---")

        page_text = page.locator("body").inner_text()
        print(page_text)

        # Определяем результат
        if page.get_by_text(
            "Kein freier Termin verfügbar",
            exact=True
        ).count() > 0:
            print("\nРЕЗУЛЬТАТ: СВОБОДНЫХ ТЕРМИНОВ НЕТ")

        else:
            print("\nРЕЗУЛЬТАТ: НУЖНО ПРОВЕРИТЬ СОДЕРЖИМОЕ СТРАНИЦЫ")

        page.screenshot(
            path="chemnitz_step4.png",
            full_page=True
        )

        input("\nEnter zum Schließen drücken...")
        browser.close()


if __name__ == "__main__":
    main()
