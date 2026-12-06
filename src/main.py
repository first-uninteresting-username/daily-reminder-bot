from os import environ

from slack_bolt import Ack, App, Respond
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from src.const import DB_PATH
from src.lookup_helpers import extract_command, lookup_timezone
from src.reminder import Reminder
from src.reminder_store import ReminderStore
from src.responses import ACK_RESPONSE, BAN_RESPONSE, NO_BAN_REASON, USAGE_RESPONSE

SLACK_BOT_TOKEN = environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = environ["SLACK_APP_TOKEN"]

app = App(token=SLACK_BOT_TOKEN)


@app.command("/daily-reminder-create")
def handle_create_command(
    ack: Ack, respond: Respond, command: dict[str, object], client: WebClient
):
    _ = ack()

    textuser = extract_command(command)
    if textuser is None:
        return
    text, user = textuser

    tz_name = lookup_timezone(client, user)
    if tz_name is None:
        return

    with ReminderStore(DB_PATH) as store:
        ban = store.is_banned(user)
        if ban is not None:
            _ = respond(
                BAN_RESPONSE.format(
                    banned_at=ban.banned_at, reason=ban.reason or NO_BAN_REASON
                )
            )
            return
        reminder = Reminder.from_message(text, user, tz_name)
        if reminder is None:
            _ = respond(USAGE_RESPONSE)
            return
        id = store.add(reminder)
        _ = respond(ACK_RESPONSE.format(id=id))


if __name__ == "__main__":
    SocketModeHandler(app, SLACK_APP_TOKEN).start()
