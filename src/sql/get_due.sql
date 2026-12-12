SELECT * FROM reminders
WHERE next_fire_at < :now
ORDER BY next_fire_at, id;
