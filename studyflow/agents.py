"""Agent pipeline for the StudyFlow Concierge demo."""

from __future__ import annotations

import calendar
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from .security import contains_secret, sanitize_text, title_case_safe
from .store import Task, TaskStore, days_until


MONTHS = {name.lower(): number for number, name in enumerate(calendar.month_name) if name}
MONTHS.update({name.lower(): number for number, name in enumerate(calendar.month_abbr) if name})
WEEKDAYS = {name.lower(): number for number, name in enumerate(calendar.day_name)}


@dataclass
class AgentResult:
    reply: str
    tasks_created: list[dict]
    plan: list[dict]
    reminders: list[str]
    safety: str


class IntakeAgent:
    """Extracts task candidates and dates from a student's natural language."""

    task_markers = re.compile(r"\b(?:assignment|project|exam|quiz|presentation|video|writeup|report|homework|capstone|demo)\b", re.I)

    def parse(self, message: str) -> list[dict]:
        text = sanitize_text(message)
        if contains_secret(text):
            return [{
                "blocked": True,
                "reason": "Your message looks like it may include a secret. Remove keys or passwords before saving tasks.",
            }]

        parts = re.split(r"\band\b|,|;", text, flags=re.I)
        candidates = [part.strip(" .") for part in parts if self.task_markers.search(part)]
        if not candidates and text:
            candidates = [text]

        parsed = []
        for candidate in candidates[:6]:
            due = self._extract_due_date(candidate) or self._extract_due_date(text) or (date.today() + timedelta(days=7))
            title = self._extract_title(candidate)
            parsed.append({
                "title": title_case_safe(title),
                "due_date": due.isoformat(),
                "notes": candidate,
                "priority": self._priority_for(due, candidate),
            })
        return parsed

    def _extract_title(self, text: str) -> str:
        cleaned = re.sub(r"\b(due|by|before|on|tomorrow|today|next\s+\w+)\b.*$", "", text, flags=re.I).strip()
        cleaned = re.sub(r"\b(i have|i need to|need to|make|finish|submit|complete|prepare)\b", "", cleaned, flags=re.I).strip()
        return cleaned or text[:80]

    def _priority_for(self, due: date, text: str) -> str:
        if re.search(r"\b(urgent|important|final|deadline)\b", text, re.I):
            return "high"
        if (due - date.today()).days <= 2:
            return "high"
        if (due - date.today()).days <= 5:
            return "medium"
        return "low"

    def _extract_due_date(self, text: str) -> date | None:
        lower = text.lower()
        today = date.today()
        if "today" in lower:
            return today
        if "tomorrow" in lower:
            return today + timedelta(days=1)

        relative = re.search(r"\bin\s+(\d{1,2})\s+days?\b", lower)
        if relative:
            return today + timedelta(days=int(relative.group(1)))

        iso = re.search(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b", lower)
        if iso:
            return date(int(iso.group(1)), int(iso.group(2)), int(iso.group(3)))

        slash = re.search(r"\b(\d{1,2})[/-](\d{1,2})(?:[/-](20\d{2}))?\b", lower)
        if slash:
            day, month = int(slash.group(1)), int(slash.group(2))
            year = int(slash.group(3) or today.year)
            return date(year, month, day)

        month_date = re.search(r"\b(\d{1,2})\s+([a-z]{3,9})\b", lower)
        if month_date and month_date.group(2) in MONTHS:
            target = date(today.year, MONTHS[month_date.group(2)], int(month_date.group(1)))
            return target if target >= today else date(today.year + 1, target.month, target.day)

        for weekday, index in WEEKDAYS.items():
            if weekday in lower:
                days_ahead = (index - today.weekday()) % 7
                if "next" in lower or days_ahead == 0:
                    days_ahead += 7
                return today + timedelta(days=days_ahead)
        return None


class PlannerAgent:
    """Builds an execution plan from saved tasks."""

    def plan(self, tasks: list[dict]) -> list[dict]:
        open_tasks = [task for task in tasks if task.get("status") != "done"]
        ordered = sorted(open_tasks, key=lambda task: (task["due_date"], {"high": 0, "medium": 1, "low": 2}.get(task["priority"], 1)))
        plan = []
        for task in ordered[:8]:
            remaining = days_until(task["due_date"])
            if remaining <= 0:
                action = "Finish or submit today."
            elif remaining <= 2:
                action = "Do a focused 90-minute completion sprint."
            elif remaining <= 5:
                action = "Split into research, build, and review sessions."
            else:
                action = "Schedule two short prep sessions this week."
            plan.append({
                "task_id": task["id"],
                "title": task["title"],
                "due_date": task["due_date"],
                "priority": task["priority"],
                "days_left": remaining,
                "next_action": action,
            })
        return plan


class ReminderAgent:
    def reminders(self, plan: list[dict]) -> list[str]:
        notes = []
        for item in plan[:5]:
            when = "today" if item["days_left"] <= 0 else f"in {item['days_left']} day(s)"
            notes.append(f"{item['title']} is due {when}: {item['next_action']}")
        return notes


class CoachAgent:
    def reply(self, created: list[dict], plan: list[dict]) -> str:
        if created:
            created_text = ", ".join(task["title"] for task in created)
            opening = f"I added {len(created)} task(s): {created_text}."
        else:
            opening = "I reviewed your current task board."
        if not plan:
            return f"{opening} You have no open deadlines right now."
        top = plan[0]
        return (
            f"{opening} Your next best move is: {top['next_action']} "
            f"Start with '{top['title']}', due on {top['due_date']}."
        )


class StudyFlowConcierge:
    def __init__(self, store: TaskStore | None = None):
        self.store = store or TaskStore()
        self.intake = IntakeAgent()
        self.planner = PlannerAgent()
        self.reminder = ReminderAgent()
        self.coach = CoachAgent()

    def handle_message(self, message: str) -> AgentResult:
        parsed = self.intake.parse(message)
        if parsed and parsed[0].get("blocked"):
            tasks = self.store.list_tasks()
            plan = self.planner.plan(tasks)
            return AgentResult(parsed[0]["reason"], [], plan, self.reminder.reminders(plan), "Blocked possible secret input.")

        created = []
        for item in parsed:
            created.append(self.store.add_task(Task(**item)))
        tasks = self.store.list_tasks()
        plan = self.planner.plan(tasks)
        return AgentResult(
            reply=self.coach.reply(created, plan),
            tasks_created=created,
            plan=plan,
            reminders=self.reminder.reminders(plan),
            safety="Local-only storage; no external transmission.",
        )

    def dashboard(self) -> dict:
        tasks = self.store.list_tasks()
        plan = self.planner.plan(tasks)
        return {
            "tasks": tasks,
            "plan": plan,
            "reminders": self.reminder.reminders(plan),
            "generated_at": datetime.now().isoformat(timespec="seconds"),
        }
