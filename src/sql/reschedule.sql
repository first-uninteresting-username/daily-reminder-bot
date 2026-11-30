UPDATE reminders
SET next_fire_at = :next_fire_at
WHERE id = :id;
