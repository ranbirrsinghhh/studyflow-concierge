"""JSON storage for StudyFlow tasks."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Iterable
from uuid import uuid4


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
TASKS_FILE = DATA_DIR / "tasks.json"


@dataclass
class Task:
    title: str
    due_date: str
    priority: str = "medium"
    status: str = "todo"
    notes: str = ""
    id: str = field(default_factory=lambda: uuid4().hex[:10])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> dict:
        return asdict(self)


class TaskStore:
    def __init__(self, path: Path = TASKS_FILE):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def list_tasks(self) -> list[dict]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save_tasks(self, tasks: Iterable[dict]) -> None:
        self.path.write_text(json.dumps(list(tasks), indent=2), encoding="utf-8")

    def add_task(self, task: Task) -> dict:
        tasks = self.list_tasks()
        tasks.append(task.to_dict())
        self.save_tasks(tasks)
        return task.to_dict()

    def update_status(self, task_id: str, status: str) -> dict | None:
        tasks = self.list_tasks()
        updated = None
        for task in tasks:
            if task["id"] == task_id:
                task["status"] = status
                updated = task
                break
        self.save_tasks(tasks)
        return updated

    def delete_task(self, task_id: str) -> bool:
        tasks = self.list_tasks()
        remaining = [task for task in tasks if task["id"] != task_id]
        self.save_tasks(remaining)
        return len(remaining) != len(tasks)

    def clear(self) -> None:
        self.save_tasks([])


def days_until(due_date: str) -> int:
    target = date.fromisoformat(due_date)
    return (target - date.today()).days
