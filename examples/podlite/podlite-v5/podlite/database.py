"""Local subscriptions and playback progress."""

import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "podlite.db"


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY,
                feed_url TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                cover_url TEXT,
                description TEXT
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS playback_progress (
                subscription_id INTEGER NOT NULL REFERENCES subscriptions(id) ON DELETE CASCADE,
                episode_key TEXT NOT NULL,
                position_seconds REAL NOT NULL CHECK (position_seconds >= 0),
                PRIMARY KEY (subscription_id, episode_key)
            )
        """)
    except sqlite3.Error:
        connection.close()
        raise
    return connection


def add_subscription(feed_url, podcast):
    connection = _connect()
    try:
        with connection:
            connection.execute(
                """INSERT INTO subscriptions
                   (feed_url, title, cover_url, description)
                   VALUES (?, ?, ?, ?)""",
                (feed_url, podcast["title"], podcast["cover_url"],
                 podcast["description"]),
            )
    finally:
        connection.close()


def list_subscriptions():
    connection = _connect()
    try:
        return [dict(row) for row in connection.execute(
            "SELECT * FROM subscriptions ORDER BY id"
        )]
    finally:
        connection.close()


def unsubscribe(podcast_id):
    connection = _connect()
    try:
        with connection:
            connection.execute(
                "DELETE FROM subscriptions WHERE id = ?", (podcast_id,)
            )
    finally:
        connection.close()


def load_progress(podcast_id, episode_key):
    with closing(_connect()) as db:
        row = db.execute(
            """SELECT position_seconds FROM playback_progress
               WHERE subscription_id = ? AND episode_key = ?""",
            (podcast_id, episode_key),
        ).fetchone()
        return row[0] if row else 0.0


def save_progress(podcast_id, episode_key, seconds):
    with closing(_connect()) as db, db:
        db.execute(
            """INSERT INTO playback_progress (subscription_id, episode_key, position_seconds)
               VALUES (?, ?, ?)
               ON CONFLICT(subscription_id, episode_key)
               DO UPDATE SET position_seconds = excluded.position_seconds""",
            (podcast_id, episode_key, seconds),
        )


def clear_progress(podcast_id, episode_key):
    with closing(_connect()) as db, db:
        db.execute(
            "DELETE FROM playback_progress WHERE subscription_id = ? AND episode_key = ?",
            (podcast_id, episode_key),
        )
