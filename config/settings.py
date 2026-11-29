from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

URL = "https://www-19.stadt-chemnitz.de/"
SERVICE_PLUS_BUTTON = "#button-plus-415"
SERVICE_INPUT = "#input-415"

HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
TIMEOUT = int(os.getenv("TIMEOUT", "30000"))

# Папки
SCREENSHOT_DIR = BASE_DIR / "screenshots"
LOG_DIR = BASE_DIR / "logs"
DATA_DIR = BASE_DIR / "data"

for d in (SCREENSHOT_DIR, LOG_DIR, DATA_DIR):
    d.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "monitor.db"

# Brevo
BREVO_API_KEY = os.getenv("BREVO_API_KEY", "")
BREVO_SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL", "")
BREVO_SENDER_NAME = os.getenv("BREVO_SENDER_NAME", "Chemnitz Termin Monitor")
BREVO_TO_EMAIL = os.getenv("BREVO_TO_EMAIL", "")

# Сколько раз пытаться при ошибке
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))