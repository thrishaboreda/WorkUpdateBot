import json
import os
from datetime import datetime

DATA_FILE = "tasks.json"


def load_data():
    if not os.path.exists(DATA_FILE):
        return {
            "last_update_id": None,
            "next_task_id": 1,
            "tasks": [],
        }

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def create_tables():
    if not os.path.exists(DATA_FILE):
        save_data(
            {
                "last_update_id": None,
                "next_task_id": 1,
                "tasks": [],
            }
        )


def add_task(chat_id, task, created_at, follow_up_at):
    data = load_data()

    new_task = {
        "id": data["next_task_id"],
        "chat_id": str(chat_id),
        "task": task,
        "status": "Pending",
        "created_at": created_at.isoformat(),
        "follow_up_at": follow_up_at.isoformat(),
        "follow_up_sent": False,
    }

    data["tasks"].append(new_task)
    data["next_task_id"] += 1
    save_data(data)

    return new_task["id"]


def get_pending_tasks():
    data = load_data()

    return [
        task
        for task in data["tasks"]
        if task["status"] != "Completed"
    ]


def get_due_tasks():
    data = load_data()
    current_time = datetime.utcnow().isoformat()

    return [
        task
        for task in data["tasks"]
        if task["status"] != "Completed"
        and not task["follow_up_sent"]
        and task["follow_up_at"] <= current_time
    ]


def mark_follow_up_sent(task_id):
    data = load_data()

    for task in data["tasks"]:
        if task["id"] == task_id:
            task["follow_up_sent"] = True
            break

    save_data(data)


def mark_task_completed(task_id, chat_id):
    data = load_data()

    for task in data["tasks"]:
        if (
            task["id"] == task_id
            and str(task["chat_id"]) == str(chat_id)
            and task["status"] != "Completed"
        ):
            task["status"] = "Completed"
            save_data(data)
            return True

    return False


def get_last_update_id():
    return load_data().get("last_update_id")


def save_last_update_id(update_id):
    data = load_data()
    data["last_update_id"] = update_id
    save_data(data)