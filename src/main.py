from logging import Logger
from os import environ

from slack_bolt import App, Say
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from src.lookup_helpers import extract_dm, lookup_timezone
from src.reminder import Reminder
from src.responses import USAGE_RESPONSE

SLACK_BOT_TOKEN = environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = environ["SLACK_APP_TOKEN"]

app = App(token=SLACK_BOT_TOKEN)


@app.event("message")
def handle_dm(event: dict[str, object], say: Say, client: WebClient, logger: Logger):
    if event.get("channel_type") != "im":
        return
    if "bot_id" in event or "subtype" in event:
        return

    textuser = extract_dm(event)
    if textuser is None:
        return
    text, user = textuser

    tz_name = lookup_timezone(client, user)
    if tz_name is None:
        return

    reminder = Reminder.from_message(text, user, tz_name)
    if reminder is None:
        _ = say(USAGE_RESPONSE)


if __name__ == "__main__":
    SocketModeHandler(app, SLACK_APP_TOKEN).start()
