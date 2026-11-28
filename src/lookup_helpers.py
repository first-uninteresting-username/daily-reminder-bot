from typing import cast

from slack_sdk import WebClient


def extract_dm(event: dict[str, object]) -> tuple[str, str] | None:
    text = event.get("text")
    user = event.get("user")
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
