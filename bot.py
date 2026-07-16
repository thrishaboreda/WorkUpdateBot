import os
from datetime import datetime, timedelta

import requests

from database import (
    add_task,
    create_tables,
    get_due_tasks,
    get_last_update_id,
    get_pending_tasks,
    mark_follow_up_sent,
    mark_task_completed,
    save_last_update_id,
)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ALLOWED_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN secret is missing.")

if not ALLOWED_CHAT_ID:
    raise ValueError("TELEGRAM_CHAT_ID secret is missing.")

BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"


def send_message(chat_id, message):
    response = requests.post(
        f"{BASE_URL}/sendMessage",
        data={
            "chat_id": chat_id,
            "text": message,
        },
        timeout=30,
    )
    response.raise_for_status()


def process_messages():
    last_update_id = get_last_update_id()

    params = {"timeout": 0}

    if last_update_id is not None:
        params["offset"] = last_update_id + 1

    response = requests.get(
        f"{BASE_URL}/getUpdates",
        params=params,
        timeout=30,
    )
    response.raise_for_status()

    updates = response.json().get("result", [])

    for update in updates:
        update_id = update["update_id"]
        save_last_update_id(update_id)

        message = update.get("message")

        if not message:
            continue

        chat_id = str(message["chat"]["id"])
        text = message.get("text", "").strip()

        if chat_id != str(ALLOWED_CHAT_ID):
            continue

        if text == "/start":
            send_message(
                chat_id,
                "Welcome to your Task Follow-up Bot.\n\n"
                "Commands:\n"
                "/addtask Task name\n"
                "/tasks\n"
                "/done Task_ID",
            )

        elif text.startswith("/addtask"):
            task_name = text.replace("/addtask", "", 1).strip()

            if not task_name:
                send_message(
                    chat_id,
                    "Please enter the task after /addtask.\n\n"
                    "Example:\n"
                    "/addtask Complete the Power BI dashboard",
                )
                continue

            created_at = datetime.utcnow()
            follow_up_at = follow_up_at = created_at + timedelta(minutes=1)
            add_task(
                chat_id,
                task_name,
                created_at,
                follow_up_at,
            )

            send_message(
                chat_id,
                f"✅ Task saved:\n\n{task_name}\n\n"
                "I will follow up after 1 hour.",
            )

        elif text == "/tasks":
            tasks = get_pending_tasks()

            user_tasks = [
                task for task in tasks
                if str(task["chat_id"]) == chat_id
            ]

            if not user_tasks:
                send_message(chat_id, "You have no pending tasks.")
                continue

            task_list = "📋 Pending Tasks\n\n"

            for task in user_tasks:
                task_list += (
                    f"ID: {task['id']}\n"
                    f"Task: {task['task']}\n"
                    f"Status: {task['status']}\n\n"
                )

            send_message(chat_id, task_list)

        elif text.startswith("/done"):
            task_id_text = text.replace("/done", "", 1).strip()

            if not task_id_text.isdigit():
                send_message(
                    chat_id,
                    "Please provide the task ID.\n\n"
                    "Example:\n"
                    "/done 1",
                )
                continue

            completed = mark_task_completed(
                int(task_id_text),
                chat_id,
            )

            if completed:
                send_message(
                    chat_id,
                    f"🎉 Task {task_id_text} marked as completed.",
                )
            else:
                send_message(
                    chat_id,
                    "Task not found or already completed.",
                )

        else:
            send_message(
                chat_id,
                "I did not understand that command.\n\n"
                "Use:\n"
                "/addtask Task name\n"
                "/tasks\n"
                "/done Task_ID",
            )


def send_due_follow_ups():
    due_tasks = get_due_tasks()

    for task in due_tasks:
        send_message(
            task["chat_id"],
            "⏰ One-hour follow-up\n\n"
            f"Task ID: {task['id']}\n"
            f"Task: {task['task']}\n\n"
            "Please send your update.\n\n"
            f"If completed, reply:\n/done {task['id']}",
        )

        mark_follow_up_sent(task["id"])


def main():
    create_tables()
    process_messages()
    send_due_follow_ups()
    print("Task follow-up check completed successfully.")


if __name__ == "__main__":
    main()