"""Local web server for StudyFlow Concierge."""

from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from studyflow.agents import StudyFlowConcierge
from studyflow.security import security_note
from studyflow.store import TaskStore


ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
store = TaskStore()
concierge = StudyFlowConcierge(store)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/dashboard":
            self.send_json(concierge.dashboard())
            return
        if path == "/api/security":
            self.send_json(security_note())
            return
        self.serve_static(path)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        payload = self.read_json()
        if path == "/api/chat":
            result = concierge.handle_message(payload.get("message", ""))
            self.send_json(result.__dict__)
            return
        if path == "/api/task/status":
            updated = store.update_status(payload.get("id", ""), payload.get("status", "todo"))
            self.send_json({"ok": bool(updated), "task": updated})
            return
        if path == "/api/task/delete":
            self.send_json({"ok": store.delete_task(payload.get("id", ""))})
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Unknown endpoint")

    def do_DELETE(self) -> None:
        if urlparse(self.path).path == "/api/tasks":
            store.clear()
            self.send_json({"ok": True})
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Unknown endpoint")

    def read_json(self) -> dict:
        length = int(self.headers.get("content-length", "0"))
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def send_json(self, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def serve_static(self, path: str) -> None:
        target = WEB / ("index.html" if path == "/" else path.lstrip("/"))
        try:
            target = target.resolve()
            target.relative_to(WEB.resolve())
        except ValueError:
            self.send_error(HTTPStatus.FORBIDDEN)
            return
        if not target.exists() or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        content = target.read_bytes()
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format: str, *args) -> None:
        return


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("StudyFlow Concierge running at http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()
