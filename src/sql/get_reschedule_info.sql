SELECT next_fire_at, repeats_daily, time_zone FROM reminders
WHERE id = :id;
