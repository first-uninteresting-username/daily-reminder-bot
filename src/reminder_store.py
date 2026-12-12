import sqlite3
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from types import TracebackType
from typing import Self, cast
from zoneinfo import ZoneInfo

from src.reminder import Reminder


class ReminderNotFoundError(LookupError):
    def __init__(self, id: int) -> None:
        super().__init__(f"no reminder with id {id}")
        self.id: int = id


@dataclass(frozen=True)
class Ban:
    reason: str | None
    banned_at: int


class ReminderStore:
    def __init__(self, path: str) -> None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn: sqlite3.Connection = sqlite3.connect(path)
        _ = self.conn.execute("PRAGMA secure_delete = ON")
        _ = self.conn.executescript(read_sql_file("create_reminders_table.sql"))
        _ = self.conn.executescript(read_sql_file("create_banned_users_table.sql"))

        self.conn.row_factory = sqlite3.Row

    # Return the id
    def add(self, r: Reminder) -> int:
        d = {
            "text": r.text,
            "time": r.time.isoformat(),
            "repeats_daily": bool_to_int_sql(r.repeats_daily),
            "user": r.user,
            "time_zone": r.time_zone,
            "next_fire_at": int(r.next_fire_at.timestamp()),
            "date": r.date.isoformat() if r.date is not None else None,
        }
        with self.conn:
            row = cast(
                sqlite3.Row | None,
                self.conn.execute(read_sql_file("add_row.sql"), d).fetchone(),
            )
        if row is None:
            raise RuntimeError("INSERT ... RETURNING id returned no row")

        return cast(int, row["id"])

    # Return true if reminder was deleted
    def delete(self, id: int, user: str) -> bool:
        with self.conn:
            cursor = self.conn.execute(
                read_sql_file("delete_reminder.sql"), {"id": id, "user": user}
            )
        return cursor.rowcount == 1

    def list_all(self) -> list[Reminder]:
        rows: list[sqlite3.Row] = self.conn.execute(
            read_sql_file("get_all.sql")
        ).fetchall()
        return rows_to_reminder_list(rows)

    # List all reminders for user id
    def list_for_user(self, user: str) -> list[Reminder]:
        rows: list[sqlite3.Row] = self.conn.execute(
            read_sql_file("get_for_user.sql"), {"user": user}
        ).fetchall()
        return rows_to_reminder_list(rows)

    # Get earliest time when one of the reminders should fire
    def get_first_due_time(self) -> int | None:
        row = cast(
            sqlite3.Row | None,
            self.conn.execute(read_sql_file("get_first_due.sql")).fetchone(),
        )
        if row is None:
            return None
        return cast("int", row["next_fire_at"])

    # Reschedule a daily reminder by one day.
    def reschedule(self, id: int, now: int) -> None:
        row = cast(
            sqlite3.Row | None,
            self.conn.execute(
                read_sql_file("get_reschedule_info.sql"), {"id": id}
            ).fetchone(),
        )
        if row is None:
            raise ReminderNotFoundError(id)

        next_fire_at = cast(int, row["next_fire_at"])  # this is unix timestamp
        repeats_daily = int_to_bool_sql(cast(int, row["repeats_daily"]))
        zone = ZoneInfo(cast(str, row["time_zone"]))
        if not repeats_daily:
            raise ValueError(f"reminder {id} is one-off and cannot be rescheduled")
        t = datetime.fromtimestamp(next_fire_at, tz=zone)
        while int(t.timestamp()) <= now:
            t = t + timedelta(days=1)
        with self.conn:
            cursor = self.conn.execute(
                read_sql_file("reschedule.sql"),
                {"id": id, "next_fire_at": int(t.timestamp())},
            )
            if cursor.rowcount != 1:
                raise ReminderNotFoundError(id)

    def get_due(self, now: int) -> list[Reminder]:
        rows: list[sqlite3.Row] = self.conn.execute(
            read_sql_file("get_due.sql"), {"now": now}
        ).fetchall()
        return rows_to_reminder_list(rows)

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def ban(self, user: str, reason: str | None = None) -> Ban | None:
        with self.conn:
            cursor = self.conn.execute(
                read_sql_file("ban_user.sql"),
                {
                    "user": user,
                    "banned_at": int(datetime.now(UTC).timestamp()),
                    "reason": reason,
                },
            )
            if cursor.rowcount == 1:
                return None
            row = cast(
                sqlite3.Row | None,
                self.conn.execute(
                    read_sql_file("is_user_banned.sql"), {"user": user}
                ).fetchone(),
            )
        if row is None:
            raise RuntimeError(f"ban for {user} conflicted but no row was found")
        return row_to_ban(row)

    # Return the user's ban, or None if the user isn't banned
    def is_banned(self, user: str) -> Ban | None:
        row = cast(
            sqlite3.Row | None,
            self.conn.execute(
                read_sql_file("is_user_banned.sql"), {"user": user}
            ).fetchone(),
        )
        if row is None:
            return None
        return row_to_ban(row)

    # Return the removed ban, or None if the user was not banned.
    def unban(self, user: str) -> Ban | None:
        with self.conn:
            row = cast(
                sqlite3.Row | None,
                self.conn.execute(
                    read_sql_file("unban_user.sql"), {"user": user}
                ).fetchone(),
            )
        if row is None:
            return None
        return row_to_ban(row)


def rows_to_reminder_list(rows: list[sqlite3.Row]) -> list[Reminder]:
    reminders: list[Reminder] = []
    for row in rows:
        z = cast(str, row["time_zone"])
        zone = ZoneInfo(z)
        r = Reminder(
            text=cast(str, row["text"]),
            time=time_from_sql(cast(str, row["time"]), zone),
            repeats_daily=int_to_bool_sql(cast(int, row["repeats_daily"])),
            user=cast(str, row["user"]),
            time_zone=z,
            next_fire_at=datetime.fromtimestamp(
                cast(int, row["next_fire_at"]), tz=zone
            ),
            date=date_from_sql(cast(str, row["date"])),
            id=cast(int, row["id"]),
        )
        reminders.append(r)
    return reminders


def row_to_ban(row: sqlite3.Row) -> Ban:
    return Ban(
        reason=cast(str | None, row["reason"]),
        banned_at=cast(int, row["banned_at"]),
    )


def read_sql_file(file_name: str) -> str:
    file = Path(__file__).parent / "sql" / file_name
    return file.read_text(encoding="utf-8")


def time_from_sql(text: str, zone: ZoneInfo) -> time:
    parsed = time.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=zone)
    return parsed


def date_from_sql(text: str | None) -> date | None:
    if text is None:
        return None
    return date.fromisoformat(text)


def int_to_bool_sql(bit: int) -> bool:
    # Who needs to check if the integer is correct? /j
    return bit == 1


def bool_to_int_sql(b: bool) -> int:
    return 1 if b else 0
