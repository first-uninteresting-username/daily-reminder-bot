INSERT INTO reminders (
    text,
    time,
    repeats_daily,
    user,
    time_zone,
    next_fire_at,
    date
)
VALUES (
    :text,
    :time,
    :repeats_daily,
    :user,
    :time_zone,
    :next_fire_at,
    :date
)
RETURNING id;
