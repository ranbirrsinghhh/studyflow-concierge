"""Minimal MCP-style stdio server for StudyFlow task tools.

This demonstrates the project's tool layer without requiring external packages.
It supports initialize, tools/list, and tools/call JSON-RPC messages over stdin.
"""

from __future__ import annotations

import json
import sys

from studyflow.agents import StudyFlowConcierge
from studyflow.store import TaskStore


store = TaskStore()
concierge = StudyFlowConcierge(store)


TOOLS = [
    {
        "name": "studyflow_dashboard",
        "description": "Return saved tasks, prioritized plan, and reminder feed.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "studyflow_add_deadlines",
        "description": "Extract deadlines from a natural-language student message.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "message": {"type": "string", "description": "Student deadline message."}
            },
            "required": ["message"],
        },
    },
]


def respond(message_id, result=None, error=None):
    payload = {"jsonrpc": "2.0", "id": message_id}
    if error:
        payload["error"] = error
    else:
        payload["result"] = result
    print(json.dumps(payload), flush=True)


def handle(request: dict) -> None:
    method = request.get("method")
    message_id = request.get("id")
    params = request.get("params", {})

    if method == "initialize":
        respond(message_id, {
            "protocolVersion": "2024-11-05",
            "serverInfo": {"name": "studyflow-concierge", "version": "1.0.0"},
            "capabilities": {"tools": {}},
        })
        return

    if method == "tools/list":
        respond(message_id, {"tools": TOOLS})
        return

    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments", {})
        if name == "studyflow_dashboard":
            text = json.dumps(concierge.dashboard(), indent=2)
            respond(message_id, {"content": [{"type": "text", "text": text}]})
            return
        if name == "studyflow_add_deadlines":
            result = concierge.handle_message(arguments.get("message", ""))
            text = json.dumps(result.__dict__, indent=2)
            respond(message_id, {"content": [{"type": "text", "text": text}]})
            return
        respond(message_id, error={"code": -32602, "message": f"Unknown tool: {name}"})
        return

    if method == "notifications/initialized":
        return

    respond(message_id, error={"code": -32601, "message": f"Unknown method: {method}"})


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            handle(json.loads(line))
        except Exception as exc:
            respond(None, error={"code": -32000, "message": str(exc)})


if __name__ == "__main__":
    main()
