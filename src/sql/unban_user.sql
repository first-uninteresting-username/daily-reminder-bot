DELETE FROM banned_users WHERE user = :user
RETURNING reason, banned_at;
