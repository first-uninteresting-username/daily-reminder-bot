INSERT INTO banned_users (
    user,
    banned_at,
    reason
)
VALUES (
    :user,
    :banned_at,
    :reason
)
ON CONFLICT (user) DO NOTHING;
