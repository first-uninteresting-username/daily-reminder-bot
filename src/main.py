from logging import Logger
from os import environ
from typing import Any

from slack_bolt import App, Say
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from .reminder import Reminder
from .responses import USAGE_RESPONSE

SLACK_BOT_TOKEN = environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = environ["SLACK_APP_TOKEN"]

app = App(token=SLACK_BOT_TOKEN)


@app.event("message")
def handle_dm(event: dict[str, Any], say: Say, client: WebClient, logger: Logger):
    if event.get("channel_type") != "im":
        return
    if "bot_id" in event or "subtype" in event:
        return

    text = event.get("text", "")
    user = event.get("user", "")
    # So basedpyright doesn't complain about types
    if not isinstance(text, str):
        return
    if not isinstance(user, str):
        return

    info = client.users_info(user=user)
    tz_name = info["user"]["tz"]

    reminder = Reminder.from_message(text, user, tz_name)
    if reminder is None:
        _ = say(USAGE_RESPONSE)


if __name__ == "__main__":
    SocketModeHandler(app, SLACK_APP_TOKEN).start()
