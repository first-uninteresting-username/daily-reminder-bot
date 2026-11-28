from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, tzinfo
from zoneinfo import ZoneInfo


@dataclass
class Reminder:
    text: str
    time: time
    repeats_daily: bool
    user: str
    time_zone: str
    next_fire_at: datetime
    date: date | None = None
    id: int | None = None

    # Todo: Change None returns to errors
    @classmethod
    def from_message(cls, message: str, user: str, time_zone: str) -> "Reminder | None":
        text, separator, time_str = message.rpartition(" - ")
        if separator == "":
            return None

        parsed = parse_iso(time_str, time_zone)
        if parsed is None:
            return None

        dt, tz = parsed
        now = datetime.now(tz=tz)
        if isinstance(dt, time):
            repeats = True
            t = dt
            d = None
            next_fire_at = datetime.combine(
                now.date(), t.replace(tzinfo=None), tzinfo=tz
            )
            if now > next_fire_at:
                next_fire_at += timedelta(days=1)
        else:
            repeats = False
            dt = dt.replace(tzinfo=tz)
            t = dt.timetz()
            d = dt.date()
            if now > dt:
                return None
            next_fire_at = dt

        return Reminder(
            text=text,
            time=t,
            repeats_daily=repeats,
            user=user,
            time_zone=time_zone,
            next_fire_at=next_fire_at,
            date=d,
        )


def parse_iso(s: str, zone: str) -> tuple[time | datetime, tzinfo] | None:
    s = s.strip()
    for cls in (time, datetime):
        try:
            dt = cls.fromisoformat(s)
        except ValueError:
            continue
        tz = dt.tzinfo if dt.tzinfo is not None else ZoneInfo(zone)
        return dt, tz
    return None
