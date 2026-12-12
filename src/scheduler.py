import logging
from collections.abc import Callable
from datetime import UTC, datetime
from math import floor
from threading import Event, Thread, current_thread

from src.reminder import Reminder
from src.reminder_store import ReminderStore

logger = logging.getLogger(__name__)

type SendFn = Callable[[str, str], None]

type NowFn = Callable[[], int]

RETRY_DELAY_SECONDS = 60


def unix_now() -> int:
    return floor(datetime.now(tz=UTC).timestamp())


class ThreadExistsError(RuntimeError):
    pass


class NoIDReminderError(RuntimeError):
    pass


class Scheduler:
    db_path: str
    send: SendFn
    now: NowFn
    wake_event: Event
    stopping: bool
    thread: Thread | None

    def __init__(self, db_path: str, send: SendFn, now: NowFn = unix_now) -> None:
        self.db_path = db_path
        self.send = send
        self.now = now
        self.wake_event = Event()
        self.stopping = False
        self.thread = None

    def start(self) -> None:
        if self.thread is not None:
            raise ThreadExistsError

        self.thread = Thread(target=self._run, daemon=True)
        self.thread.start()

    def wake(self) -> None:
        self.wake_event.set()

    def stop(self) -> None:
        self.stopping = True
        self.wake()
        if (self.thread is None) or self.thread is current_thread():
            return

        self.thread.join()

    def run_once(self) -> int | None:
        with ReminderStore(self.db_path) as store:
            current = self.now()
            for reminder in store.get_due(current):
                try:
                    self._fire(store, reminder, current)
                except Exception:
                    logger.exception("failed to fire reminder %s", reminder.id)

            return store.get_first_due_time()

    def _fire(self, store: ReminderStore, reminder: Reminder, current: int) -> None:
        if reminder.id is None:
            raise NoIDReminderError

        if store.is_banned(reminder.user):
            _ = store.delete(reminder.id, reminder.user)
            return

        self.send(reminder.user, reminder.text)

        if reminder.repeats_daily:
            store.reschedule(reminder.id, current)
        else:
            _ = store.delete(reminder.id, reminder.user)

    def _run(self) -> None:
        while not self.stopping:
            try:
                next_due = self.run_once()
            except Exception:
                logger.exception(
                    "scheduler pass failed, retrying in %s s", RETRY_DELAY_SECONDS
                )
                timeout = RETRY_DELAY_SECONDS
            else:
                if next_due is None:
                    timeout = None
                else:
                    timeout = max(1, next_due - self.now())
            _ = self.wake_event.wait(timeout)
            self.wake_event.clear()
