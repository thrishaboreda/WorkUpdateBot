import sqlite3
from datetime import datetime

DATABASE_NAME = "tasks.db"


def connect():
    return sqlite3.connect(DATABASE_NAME)


def create_tables():
    with connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT NOT NULL,
                task TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TEXT NOT NULL,
                follow_up_at TEXT NOT NULL,
                follow_up_sent INTEGER NOT NULL DEFAULT 0
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS bot_state (
                key TEXT PRIMARY KEY,
                value TEXT
            )
            """
        )


def add_task(chat_id, task, created_at, follow_up_at):
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO tasks (
                chat_id,
                task,
                status,
                created_at,
                follow_up_at,
                follow_up_sent
            )
            VALUES (?, ?, 'Pending', ?, ?, 0)
            """,
            (
                str(chat_id),
                task,
                created_at.isoformat(),
                follow_up_at.isoformat(),
            ),
        )


def get_pending_tasks():
    with connect() as connection:
        connection.row_factory = sqlite3.Row

        return connection.execute(
            """
            SELECT *
            FROM tasks
            WHERE status != 'Completed'
            ORDER BY created_at
            """
        ).fetchall()


def get_due_tasks():
    current_time = datetime.utcnow().isoformat()

    with connect() as connection:
        connection.row_factory = sqlite3.Row

        return connection.execute(
            """
            SELECT *
            FROM tasks
            WHERE status != 'Completed'
              AND follow_up_sent = 0
              AND follow_up_at <= ?
            """,
            (current_time,),
        ).fetchall()


def mark_follow_up_sent(task_id):
    with connect() as connection:
        connection.execute(
            """
            UPDATE tasks
            SET follow_up_sent = 1
            WHERE id = ?
            """,
            (task_id,),
        )


def mark_task_completed(task_id, chat_id):
    with connect() as connection:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET status = 'Completed'
            WHERE id = ?
              AND chat_id = ?
            """,
            (task_id, str(chat_id)),
        )

        return cursor.rowcount > 0


def get_last_update_id():
    with connect() as connection:
        row = connection.execute(
            """
            SELECT value
            FROM bot_state
            WHERE key = 'last_update_id'
            """
        ).fetchone()

        return int(row[0]) if row else None


def save_last_update_id(update_id):
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO bot_state (key, value)
            VALUES ('last_update_id', ?)
            ON CONFLICT(key)
            DO UPDATE SET value = excluded.value
            """,
            (str(update_id),),
        )