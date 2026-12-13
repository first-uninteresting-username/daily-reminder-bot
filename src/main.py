import logging
import signal
from os import environ
from threading import Event
from types import FrameType

from slack_bolt import Ack, App, Respond
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from src.const import ADDITIONAL_NOTES, DB_PATH, HOSTING, OPERATOR_EMAIL, OPERATOR_NAME
from src.lookup_helpers import extract_command, format_reminder_rows, lookup_timezone
from src.reminder import Reminder
from src.reminder_store import ReminderStore
from src.responses import (
    ACK_RESPONSE,
    BAN_RESPONSE,
    INVALID_ID_RESPONSE,
    NO_BAN_REASON,
    NO_REMINDER_RESPONSE,
    PRIVACY_POLICY_RESPONSE,
    SUCCESSFULL_DELETION_RESPONSE,
    TERMS_OF_SERVICE_RESPONSE,
    UNSUCCESSFUL_DELETION_RESPONSE,
    USAGE_RESPONSE,
)
from src.scheduler import Scheduler

logger = logging.getLogger(__name__)

SLACK_BOT_TOKEN = environ["SLACK_BOT_TOKEN"]
SLACK_APP_TOKEN = environ["SLACK_APP_TOKEN"]

app = App(token=SLACK_BOT_TOKEN)


def send_dm(user: str, text: str) -> None:
    _ = app.client.chat_postMessage(channel=user, text=text)


scheduler = Scheduler(
    db_path=DB_PATH,
    send=send_dm,
)


@app.error
def log_unhandled_error(
    error: Exception, body: dict[str, object], logger: logging.Logger
) -> None:
    logger.error("unhandled error in %s", body.get("command"), exc_info=error)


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
        scheduler.wake()
        _ = respond(ACK_RESPONSE.format(id=id))


# List command
@app.command("/daily-reminder-list")
def handle_list_command(ack: Ack, respond: Respond, command: dict[str, object]):
    _ = ack()

    textuser = extract_command(command)
    if textuser is None:
        return
    _, user = textuser

    with ReminderStore(DB_PATH) as store:
        ban = store.is_banned(user)
        if ban is not None:
            _ = respond(
                BAN_RESPONSE.format(
                    banned_at=ban.banned_at, reason=ban.reason or NO_BAN_REASON
                )
            )
            return
        reminders = store.list_for_user(user)
        if reminders == []:
            _ = respond(NO_REMINDER_RESPONSE)
            return

        _ = respond(
            text="Your reminders",
            blocks=[
                {
                    "type": "table",
                    "column_settings": [{"align": "right"}, {"is_wrapped": True}, {}],
                    "rows": format_reminder_rows(reminders),
                }
            ],
        )


# Delete command
@app.command("/daily-reminder-delete")
def handle_delete_command(ack: Ack, respond: Respond, command: dict[str, object]):
    _ = ack()
    textuser = extract_command(command)
    if textuser is None:
        return
    text, user = textuser

    with ReminderStore(DB_PATH) as store:
        ban = store.is_banned(user)
        if ban is not None:
            _ = respond(
                BAN_RESPONSE.format(
                    banned_at=ban.banned_at, reason=ban.reason or NO_BAN_REASON
                )
            )
            return

        try:
            reminder_id = int(text)
        except ValueError:
            _ = respond(INVALID_ID_RESPONSE)
            return

        success = store.delete(reminder_id, user)
        if success:
            _ = respond(SUCCESSFULL_DELETION_RESPONSE.format(id=reminder_id))
            scheduler.wake()
            return
        else:
            _ = respond(UNSUCCESSFUL_DELETION_RESPONSE.format(id=reminder_id))
            return


# Privacy policy command
@app.command("/daily-reminder-info")
def handle_info_command(ack: Ack, respond: Respond):
    _ = ack()
    _ = respond(
        PRIVACY_POLICY_RESPONSE.format(
            operator_name=OPERATOR_NAME,
            operator_email=OPERATOR_EMAIL,
            additional_notes=ADDITIONAL_NOTES,
            hosting=HOSTING,
        )
    )
    _ = respond(
        TERMS_OF_SERVICE_RESPONSE.format(
            operator_name=OPERATOR_NAME,
            operator_email=OPERATOR_EMAIL,
            additional_notes=ADDITIONAL_NOTES,
        )
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    shutdown_requested = Event()

    def request_shutdown(signum: int, _frame: FrameType | None) -> None:
        logger.info("received %s, shutting down", signal.Signals(signum).name)
        shutdown_requested.set()

    _ = signal.signal(signal.SIGTERM, request_shutdown)
    _ = signal.signal(signal.SIGINT, request_shutdown)

    handler = SocketModeHandler(app, SLACK_APP_TOKEN)
    scheduler.start()
    try:
        handler.connect()
        logger.info("connected to Slack, waiting for events")
        _ = shutdown_requested.wait()
    finally:
        handler.close()
        scheduler.stop()
        logger.info("shutdown complete")
