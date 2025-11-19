
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL DEFAULT 'Estudiante',
  role TEXT NOT NULL DEFAULT 'Estudiante',
  bio TEXT DEFAULT '',
  cover TEXT DEFAULT '',
  avatar_blob BLOB
);
CREATE TABLE IF NOT EXISTS achievements (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  icon TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS user_achievements (
  user_id INTEGER NOT NULL,
  ach_id INTEGER NOT NULL,
  granted_at INTEGER NOT NULL DEFAULT (strftime('%s','now')),
  PRIMARY KEY (user_id, ach_id),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (ach_id) REFERENCES achievements(id) ON DELETE CASCADE
);
