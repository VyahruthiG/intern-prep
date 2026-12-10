import os
import sqlite3

DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "notes.db")


def get_db_path():
    return os.getenv("NOTES_DB", DEFAULT_DB_PATH)


def init_db():
    connection = sqlite3.connect(get_db_path())
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        connection.commit()
    finally:
        connection.close()


def get_db():
    connection = sqlite3.connect(get_db_path(), check_same_thread=False)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()