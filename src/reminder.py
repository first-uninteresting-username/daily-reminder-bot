from dataclasses import dataclass
from datetime import date, datetime, time


@dataclass
class Reminder:
    text: str
    time: time
    repeats_daily: bool
    date: date | None = None

    @classmethod
    def from_message(cls, message: str) -> "Reminder | None":
        text, separator, time_str = message.rpartition(" - ")
        if separator == "":
            return None

        dt = parse_iso(time_str)
        if dt is None:
            return None
        elif isinstance(dt, time):
            repeats = True
            t = dt
            d = None
        else:
            repeats = False
            t = dt.timetz()
            d = dt.date()

        return Reminder(
            text=text,
            time=t,
            repeats_daily=repeats,
            date=d,
        )


def parse_iso(s: str) -> time | datetime | None:
    s = s.strip()
    for cls in (time, datetime):
        try:
            return cls.fromisoformat(s)
        except ValueError:
            pass
    return None
