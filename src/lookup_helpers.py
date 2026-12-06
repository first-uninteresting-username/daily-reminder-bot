from typing import cast

from slack_sdk import WebClient

from src.reminder import Reminder


def extract_command(command: dict[str, object]) -> tuple[str, str] | None:
    text = command.get("text")
    user = command.get("user_id")
    if not isinstance(text, str) or not isinstance(user, str):
        return None
    return text, user


def lookup_timezone(client: WebClient, user: str) -> str | None:
    response = client.users_info(user=user)  # pyright: ignore[reportUnknownMemberType]
    profile = response.get("user")
    if not isinstance(profile, dict):
        return None

    checked = cast(dict[object, object], profile)
    tz = checked.get("tz")
    return tz if isinstance(tz, str) else None


REMINDER_TABLE_HEADER = ["ID", "Reminder", "When"]


def format_reminder_rows(reminders: list[Reminder]) -> list[list[dict[str, str]]]:
    rows = [REMINDER_TABLE_HEADER]
    for reminder in reminders:
        if reminder.id is None:
            raise ValueError(f"reminder {reminder.text!r} has no id")
        rows.append([str(reminder.id), reminder.text, describe_when(reminder)])
    return [[{"type": "raw_text", "text": value} for value in row] for row in rows]


def describe_when(reminder: Reminder) -> str:
    clock = reminder.time.strftime("%H:%M")
    if reminder.repeats_daily or reminder.date is None:
        return f"daily {clock}"
    return f"{reminder.date.isoformat()} {clock}"
