SELECT * FROM reminders
WHERE user = :user
ORDER BY next_fire_at, id;
