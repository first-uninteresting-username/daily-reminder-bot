from os import environ

DB_PATH = environ.get("DB_PATH", "/data/reminders.db")
