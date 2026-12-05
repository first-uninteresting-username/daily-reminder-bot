CREATE TABLE IF NOT EXISTS banned_users (
    user TEXT NOT NULL PRIMARY KEY, -- user slack id
    banned_at INTEGER NOT NULL, -- unix timestamp, when the user was banned
    reason TEXT NULL -- reason for the ban
);
