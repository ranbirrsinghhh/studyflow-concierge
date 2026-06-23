# StudyFlow Concierge: A Local-First AI Agent for Student Deadline Planning

## Subtitle

A concierge-style planning agent that turns messy student deadlines into prioritized tasks, reminders, and next actions.

## Track

Concierge Agents

## Problem

Students often manage assignments, exams, capstone submissions, writeups, demo videos, and personal responsibilities at the same time. The problem is not only remembering deadlines. The harder part is converting scattered information into a realistic plan: what is due first, what needs focused work, and what can wait.

Generic to-do lists depend on the student manually entering every detail in the correct structure. Calendar tools are useful, but they rarely explain what the student should do next. StudyFlow Concierge addresses this gap by acting like a personal planning agent that understands natural language and creates an actionable study plan.

## Solution

StudyFlow Concierge is a local-first web app with an agent pipeline. A student types a message such as: "I have my capstone writeup due next Friday, a YouTube demo video due in 5 days, and a DBMS assignment due tomorrow. Make me a plan."

The system extracts deadlines, saves tasks locally, prioritizes work, and generates reminders. The first screen is the working product: a chat interface, next-action plan, reminder feed, privacy panel, and task board.

## Why Agents

This project uses agents because the workflow needs more than one static operation. The system must interpret language, decide what matters, update memory, plan around urgency, and communicate a useful recommendation. The project is organized into four agent roles:

- Intake Agent: extracts deadlines and task names from free text.
- Planner Agent: sorts tasks by due date and priority.
- Reminder Agent: turns the plan into short reminders.
- Coach Agent: summarizes the next best action in a friendly response.

This structure makes the behavior explainable and easy to extend.

## Architecture

The app uses a Python standard-library backend and a browser frontend. Tasks are stored in a local JSON file. The frontend calls API endpoints for chat, dashboard refresh, task status updates, and deletion.

The project also includes an MCP-style stdio server. It exposes tools for retrieving the StudyFlow dashboard and adding deadlines through a natural-language message. This demonstrates how the agent can be connected to tool-based workflows without requiring a paid API or external service.

## Key Course Concepts Demonstrated

1. Agent / Multi-agent system: the app separates intake, planning, reminders, and coaching into distinct agent classes.
2. MCP Server: `mcp_server.py` provides JSON-RPC stdio tools.
3. Security features: local-only storage, no hardcoded keys, input sanitization, length limits, and secret detection.
4. Deployability: the app runs with `python app.py` and requires no dependency installation.
5. Agent skills: deadline extraction, task creation, planning, reminders, and local dashboard retrieval.

## Implementation

The implementation focuses on reliability and demo clarity. The backend avoids external dependencies so judges can run it quickly. The UI is built with plain HTML, CSS, and JavaScript. The project stores data in `data/tasks.json`, which is ignored by Git.

The system supports:

- Natural-language deadline entry.
- Automatic task creation.
- Due-date detection for today, tomorrow, weekdays, ISO dates, slash dates, and month names.
- Priority assignment based on urgency.
- Next-action planning.
- Task completion, reopening, deletion, and demo reset.

## Security and Privacy

StudyFlow Concierge is designed for student data, so privacy is central. The demo does not send personal information to any remote service. It does not require API keys. It also blocks messages that appear to contain secrets, such as passwords, tokens, or API keys. All saved data remains on the local machine.

## Project Journey

I chose the Concierge Agents track because the project solves an individual workflow problem: helping students organize personal academic responsibilities. The main design decision was to keep the app simple, visible, and practical. Instead of creating a complex hidden agent, I made each stage of the agent pipeline understandable and easy to demonstrate.

## Value

StudyFlow Concierge helps students move from stress to action. It reduces the effort of manually organizing deadlines, highlights urgent work, and gives a clear next step. It can be extended with calendar export, notifications, voice input, or a real LLM later, but the current version already demonstrates a complete agent workflow.

## Project Links

- **GitHub Repository**: [ranbirrsinghhh/studyflow-concierge](https://github.com/ranbirrsinghhh/studyflow-concierge)
- **Demo Video (YouTube)**: [Insert your YouTube video link here]
