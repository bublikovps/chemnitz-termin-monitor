# Chemnitz Termin Monitor

A small Python monitor for checking available appointments on the Chemnitz city portal.

The project opens the Chemnitz appointment portal with Playwright, selects the configured service, checks whether appointments are available, stores check history in SQLite, and can send an email notification via Brevo.

## Features

- Automated browser flow with Playwright
- Appointment availability detection
- SQLite history storage
- Email notification via Brevo
- Local one-time run mode
- Local scheduler mode
- Logs and diagnostic screenshots

## Project structure

    chemnitz-termin-monitor/
    ├── config/
    │   ├── __init__.py
    │   └── settings.py
    ├── src/
    │   ├── __init__.py
    │   ├── availability.py
    │   ├── browser.py
    │   ├── chemnitz_portal.py
    │   ├── main.py
    │   ├── notifier.py
    │   ├── scheduler_local.py
    │   └── storage.py
    ├── .env.example
    ├── .gitignore
    ├── browser_test.py
    └── requirements.txt

## Requirements

- Python 3.11+
- Chromium installed through Playwright
- Optional: Brevo account for email notifications

## Installation

Create a virtual environment:

    python -m venv .venv

Install dependencies:

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Install Playwright Chromium:

    .\.venv\Scripts\python.exe -m playwright install chromium

## Configuration

Copy `.env.example` to `.env`:

    Copy-Item .env.example .env

Then edit `.env`:

    HEADLESS=true
    TIMEOUT=30000
    MAX_RETRIES=3

    BREVO_API_KEY=your_api_key_here
    BREVO_SENDER_EMAIL=your_verified_sender@example.com
    BREVO_SENDER_NAME=Chemnitz Termin Monitor
    BREVO_TO_EMAIL=your_email@example.com

## Environment variables

| Variable | Description |
|---|---|
| `HEADLESS` | Run browser in headless mode. Use `true` or `false`. |
| `TIMEOUT` | Playwright timeout in milliseconds. |
| `MAX_RETRIES` | Number of retry attempts if a check fails. |
| `BREVO_API_KEY` | Brevo API key for email notifications. |
| `BREVO_SENDER_EMAIL` | Verified sender email in Brevo. |
| `BREVO_SENDER_NAME` | Sender name for notification emails. |
| `BREVO_TO_EMAIL` | Recipient email address. |

## One-time local run

    .\.venv\Scripts\python.exe src\main.py

## Local scheduler

    .\.venv\Scripts\python.exe -m src.scheduler_local

The scheduler checks more frequently in the morning and less frequently during the rest of the day.

## IntelliJ IDEA setup

This is a Python project. In IntelliJ IDEA, make sure the Python plugin is installed.

Use the existing virtual environment as the project interpreter:

    D:\Projects\chemnitz-termin-monitor\.venv\Scripts\python.exe

Recommended run configuration:

    Script path: src/main.py
    Working directory: project root
    Python interpreter: .venv\Scripts\python.exe

## Runtime files

The application creates local runtime files and directories:

    data/
    logs/
    screenshots/

These are ignored by Git.

## Notes

The monitor currently reliably detects the known "no appointments available" state:

    Kein freier Termin verfügbar

If the portal returns an unknown state, the application saves a diagnostic screenshot in `screenshots/`.