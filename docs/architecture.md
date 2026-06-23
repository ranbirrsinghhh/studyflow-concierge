# StudyFlow Concierge Architecture

StudyFlow Concierge is a local-first student planning agent. It turns natural-language deadline messages into saved tasks, prioritized next actions, and reminders.

```mermaid
flowchart LR
    U["Student"] --> UI["Browser UI"]
    UI --> API["Python HTTP API"]
    API --> INTAKE["Intake Agent"]
    INTAKE --> STORE["Local JSON Task Store"]
    STORE --> PLANNER["Planner Agent"]
    PLANNER --> REMINDER["Reminder Agent"]
    PLANNER --> COACH["Coach Agent"]
    COACH --> UI
    REMINDER --> UI
    MCP["MCP-style stdio server"] --> STORE
```

## Agent Roles

- **Intake Agent:** cleans user input, detects likely secrets, extracts task titles and due dates.
- **Planner Agent:** sorts open tasks by due date and priority, then recommends next actions.
- **Reminder Agent:** converts the plan into short reminder messages.
- **Coach Agent:** writes a concise response that tells the student what to do first.

## MCP Tool Layer

`mcp_server.py` exposes two tools over JSON-RPC stdio:

- `studyflow_dashboard`
- `studyflow_add_deadlines`

This keeps the project aligned with agent-tool patterns while remaining easy to run locally.

## Security

- No external account is required to run the demo.
- No API keys are stored or hardcoded.
- User input is length-limited and sanitized before storage.
- A simple secret detector blocks likely API keys, passwords, tokens, and OpenAI-style keys.
- Data stays in `data/tasks.json` on the local machine.
