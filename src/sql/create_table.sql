CREATE TABLE IF NOT EXISTS reminders (
    id INTEGER PRIMARY KEY, -- id of the message in the store
    text TEXT NOT NULL, -- message text
    time TEXT NOT NULL, -- local time in ISO 8601 format ('18:30:00')
    repeats_daily INTEGER NOT NULL, -- no bool in sql, 0 is false, 1 is true
    user TEXT NOT NULL, -- user slack id
    time_zone TEXT NOT NULL, -- IANA name, ('Europe/Warsaw')
    next_fire_at INTEGER NOT NULL, -- unix timestamp
    date TEXT -- local date in ISO 8601 format ('2026-11-28')
);
CREATE INDEX IF NOT EXISTS reminders_due ON reminders (next_fire_at); -- sort reminders
