import sqlite3
from pathlib import Path

from src.reminder import Reminder


class ReminderStore:
    def __init__(self, path: str) -> None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn: sqlite3.Connection = sqlite3.connect(path)
        schema = Path(__file__).parent / "sql" / "create_table.sql"
        _ = self.conn.executescript(schema.read_text(encoding="utf-8"))

    # Return the id
    def add(self, reminder: Reminder) -> int:
        pass

    def delete(self, id: int) -> None:
        pass

    def list_all(self) -> list[Reminder]:
        pass

    # List all reminders for the user
    def list_for_user(self, user: str) -> list[Reminder]:
        pass

    # Get earliest time when one of the reminders should fire
    def get_first_due_time(self) -> int:
        schema = Path(__file__).parent / "sql" / "get_first_due.sql"
        row = self.conn.execute(schema.read_text(encoding="utf-8")).fetchone()
        if row is None:
            # Todo: handle properly
            return 0
        return row[0]

    # Reschedule a reminder by one day
    def reschedule(self, id: int) -> None:
        pass

    def close(self):
        pass
