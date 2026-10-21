CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    token TEXT NOT NULL DEFAULT '',
    name TEXT NOT NULL COLLATE NOCASE UNIQUE,
    auth TEXT NOT NULL,
    time_created INTEGER NOT NULL,
    settings TEXT NOT NULL DEFAULT '{}',
    authority INTEGER NOT NULL DEFAULT 1 CHECK (authority IN (0, 1, 2))
);
CREATE TABLE IF NOT EXISTS quizzes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    time_created INTEGER NOT NULL,
    time_updated INTEGER NOT NULL,
    visibility INTEGER NOT NULL DEFAULT 0 CHECK (visibility IN (0, 1, 2)),
    views INTEGER NOT NULL DEFAULT 0,
    practice_plays INTEGER NOT NULL DEFAULT 0,
    quiz_data TEXT NOT NULL DEFAULT '{"questions": []}'
);
CREATE TABLE IF NOT EXISTS tag_map (
    tag TEXT NOT NULL,
    quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    PRIMARY KEY (tag, quiz_id)
);
CREATE UNIQUE INDEX IF NOT EXISTS users_active_token
    ON users(token) WHERE token != '';
