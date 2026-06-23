# 5-Minute YouTube Demo Script

## 0:00 - 0:30 Problem

“Students often have multiple deadlines at the same time: assignments, exams, project writeups, and demo videos. The hard part is not only remembering them, but deciding what to do first. StudyFlow Concierge is a local-first AI agent that turns messy deadline messages into a prioritized study plan.”

## 0:30 - 1:00 Track and Concept

“This project is for the Concierge Agents track because it helps an individual manage personal academic work. The agent keeps information local and focuses on making everyday planning easier.”

## 1:00 - 2:15 Demo

Open the app at `http://127.0.0.1:8000`.

Click **Demo**, then send the prompt:

“I have my AI capstone writeup due next Friday, a YouTube demo video due in 5 days, and a DBMS assignment due tomorrow. Make me a plan.”

Show:

- Agent response in the chat.
- Next Actions panel.
- Reminder Feed.
- Task Board.
- Mark one task as Done and show the plan refresh.

## 2:15 - 3:15 Architecture

“The app has four agent roles. The Intake Agent extracts deadlines from natural language. The Planner Agent sorts work by due date and priority. The Reminder Agent creates short reminder messages. The Coach Agent explains the next best action.”

Show `docs/architecture.md`.

## 3:15 - 4:00 MCP and Tool Use

“The project also includes an MCP-style server in `mcp_server.py`. It exposes task tools over JSON-RPC stdio, including a dashboard tool and a deadline extraction tool. This shows how the agent can be connected to external tool workflows.”

## 4:00 - 4:35 Security

“The app is local-first. It stores tasks in `data/tasks.json`, requires no API keys, sanitizes input, and blocks likely secrets. This is important because student planning can include personal information.”

## 4:35 - 5:00 Close

“StudyFlow Concierge demonstrates a useful agent workflow: understand a student’s message, take action by creating tasks, plan the next move, and keep the user informed. It is simple to run, easy to extend, and directly useful for student life.”
