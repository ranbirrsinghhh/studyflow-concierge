# StudyFlow Concierge

**GitHub Repository:** [ranbirrsinghhh/studyflow-concierge](https://github.com/ranbirrsinghhh/studyflow-concierge)

StudyFlow Concierge is a local-first AI agent demo for the **Concierge Agents** track. It helps students turn messy deadline messages into tasks, priorities, reminders, and next actions.

## Features

- Natural-language deadline intake.
- Multi-agent architecture: Intake, Planner, Reminder, and Coach agents.
- Local task storage in `data/tasks.json`.
- Browser UI with chat, next actions, reminders, and task board.
- MCP-style stdio server for agent tool calls.
- Privacy guard: no API keys, no remote services, input sanitization, and likely-secret blocking.

## Run

```powershell
.\run_studyflow.ps1
```

Open:

```text
http://127.0.0.1:8000
```

The project uses only the Python standard library. If Python is already on your PATH, you can also run `python app.py`.

## Demo Prompt

```text
I have my AI capstone writeup due next Friday, a YouTube demo video due in 5 days, and a DBMS assignment due tomorrow. Make me a plan.
```

## MCP-Style Tool Server

Run:

```bash
python mcp_server.py
```

Supported JSON-RPC methods:

- `initialize`
- `tools/list`
- `tools/call`

Tools:

- `studyflow_dashboard`
- `studyflow_add_deadlines`

## Project Structure

```text
app.py                       Local HTTP server
mcp_server.py                MCP-style stdio server
studyflow/agents.py          Agent pipeline
studyflow/store.py           Local JSON task storage
studyflow/security.py        Sanitization and secret checks
web/index.html               Browser app
web/styles.css               Interface styling
web/app.js                   Frontend behavior
docs/architecture.md         Architecture and security notes
docs/kaggle_writeup_draft.md Kaggle writeup draft
docs/demo_script.md          YouTube demo script
```

## Evaluation Mapping

- **Agent / Multi-agent system:** `studyflow/agents.py`
- **MCP Server:** `mcp_server.py`
- **Security features:** `studyflow/security.py`
- **Deployability:** standard-library app, `python app.py`
- **Agent skills:** deadline extraction, task creation, planning, reminder generation, dashboard retrieval

## Submission Notes

Use `docs/kaggle_writeup_draft.md` as the starting point for the Kaggle writeup. Use `docs/demo_script.md` for the YouTube video narration.

Before submitting on Kaggle, follow `docs/submission_checklist.md`.
