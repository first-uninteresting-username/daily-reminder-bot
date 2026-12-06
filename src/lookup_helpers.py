from typing import cast

from slack_sdk import WebClient


def extract_command(command: dict[str, object]) -> tuple[str, str] | None:
    """Return (text, user_id) from a slash-command payload.

    `text` is everything typed after the command name; it is "" when the user
    typed nothing, which the parser then rejects with the usage hint.
    """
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
