from logging import Logger
from os import environ

from slack_bolt import App, Say
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from src.const import DB_PATH
from src.lookup_helpers import extract_dm, lookup_timezone
from src.reminder import Reminder
from src.reminder_store import ReminderStore
from src.responses import BAN_RESPONSE, NO_BAN_REASON, USAGE_RESPONSE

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

    with ReminderStore(DB_PATH) as store:
        ban = store.is_banned(user)
        if ban is not None:
            _ = say(
                BAN_RESPONSE.format(
                    banned_at=ban.banned_at, reason=ban.reason or NO_BAN_REASON
                )
            )
            return
        reminder = Reminder.from_message(text, user, tz_name)
        if reminder is None:
            _ = say(USAGE_RESPONSE)
            return


if __name__ == "__main__":
    SocketModeHandler(app, SLACK_APP_TOKEN).start()
