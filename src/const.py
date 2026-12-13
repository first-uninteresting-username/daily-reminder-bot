from os import environ

# DRB stands for daily-reminder-bot

DB_PATH = environ.get("DRB_DB_PATH", "/data/reminders.db")

OPERATOR_NAME = environ.get("DRB_OPERATOR_NAME", "operator unset")
OPERATOR_EMAIL = environ.get("DRB_OPERATOR_EMAIL", "operator email unset")

ADDITIONAL_NOTES = environ.get("DRB_ADDITIONAL_NOTES", "")

HOSTING = environ.get("DRB_HOSTING", "")
