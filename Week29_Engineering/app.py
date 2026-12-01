"""Week 29 local review application, using only the Python standard library."""
import argparse
import json
import os
import secrets
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from core import Store, WorkflowError

ROOT = Path(__file__).resolve().parent
MAX_BODY = 16_384


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, store, credentials, **kwargs):
        self.store, self.credentials = store, credentials
        super().__init__(*args, **kwargs)

    def send_json(self, status, value):
        body = json.dumps(value).encode("utf-8")
        self.send_data(status, body, "application/json; charset=utf-8")

    def send_data(self, status, body, kind):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def authenticate(self):
        value = self.headers.get("Authorization", "")
        scheme, separator, token = value.partition(" ")
        if not separator or scheme.lower() != "bearer" or not token:
            return None
        return next((name for name, key in self.credentials.items()
                     if secrets.compare_digest(key, token)), None)

    def do_GET(self):
        if self.path.startswith("/api/") and self.authenticate() is None:
            self.send_json(401, {"error": "A valid Bearer token is required."})
            return
        try:
            if self.path == "/":
                self.send_data(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/api/flows":
                self.send_json(200, self.store.list_flows())
            elif self.path == "/api/knowledge":
                self.send_json(200, self.store.inventory())
            else:
                self.send_json(404, {"error": "Page not found."})
        except WorkflowError as error:
            self.send_json(409, {"error": str(error)})

    def validate_request_boundary(self):
        host = self.headers.get("Host", "")
        allowed_hosts = {f"127.0.0.1:{self.server.server_port}",
                         f"localhost:{self.server.server_port}"}
        if host not in allowed_hosts:
            self.send_json(403, {"error": "Unrecognized host."})
            return False
        origin = self.headers.get("Origin")
        if origin and origin != f"http://{host}":
            self.send_json(403, {"error": "Cross-origin requests are blocked."})
            return False
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Send JSON."})
            return False
        if self.headers.get("Transfer-Encoding") is not None:
            self.send_json(400, {"error": "Transfer-Encoding is not supported."})
            return False
        try:
            size = int(self.headers.get("Content-Length", ""))
        except (ValueError, TypeError):
            self.send_json(400, {"error": "A valid Content-Length is required."})
            return False
        if size <= 0:
            self.send_json(400, {"error": "Request body is required."})
            return False
        if size > MAX_BODY:
            self.send_json(413, {"error": "Request body is too large."})
            return False
        self.body_size = size
        return True

    def do_POST(self):
        # Authenticate before reading or parsing caller-controlled request bodies.
        actor = self.authenticate()
        if actor is None:
            self.send_json(401, {"error": "A valid Bearer token is required."})
            return
        if not self.validate_request_boundary():
            return
        try:
            raw = self.rfile.read(self.body_size)
            if len(raw) != self.body_size:
                self.send_json(400, {"error": "Incomplete request body."})
                return
            value = json.loads(raw)
            if not isinstance(value, dict):
                self.send_json(400, {"error": "Expected a JSON object."})
                return
            if self.path == "/api/create":
                result = self.store.resume(
                    self.store.create(value["question"], actor)["id"], actor)
            elif self.path == "/api/resume":
                result = self.store.resume(value["id"], actor)
            elif self.path == "/api/review":
                # Reviewers may accept or reject the machine conclusion. The HTTP API
                # intentionally does not expose arbitrary edits to that conclusion.
                if value.get("decision") not in {"approve", "reject"}:
                    self.send_json(400, {"error": "Review decision must be approve or reject."})
                    return
                result = self.store.review(value["id"], actor, value["decision"], value["reason"],
                                           value["revision"], value["binding"])
            elif self.path == "/api/update":
                result = self.store.ingest(value["document"], actor)
            elif self.path == "/api/rollback":
                self.store.rollback(value["document_id"], value["version"], actor, value["reason"])
                result = {"status": "rolled back"}
            else:
                self.send_json(404, {"error": "Unknown operation."})
                return
            self.send_json(200, result)
        except (json.JSONDecodeError, ValueError, KeyError, TypeError, AttributeError) as error:
            self.send_json(400, {"error": str(error)})
        except WorkflowError as error:
            self.send_json(409, {"error": str(error)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "runtime" / "workflow.sqlite")
    parser.add_argument("--port", type=int, default=8029)
    parser.add_argument("--demo", action="store_true", help="Create a pending workflow and print its evidence.")
    args = parser.parse_args()
    store = Store(args.db)
    store.seed()
    if args.demo:
        flow = store.create("Can Employee A approve Expense X under the current policy?")
        print(json.dumps(store.resume(flow["id"]), indent=2))
        return
    credentials = {name: secrets.token_urlsafe(24) for name in ("user", "reviewer-1", "admin")}
    print("Local demo access tokens, regenerated on each start", flush=True)
    for role, token in credentials.items():
        print(f"{role} = {token}", flush=True)
    with ThreadingHTTPServer(("127.0.0.1", args.port),
                             partial(Handler, store=store, credentials=credentials)) as server:
        print(f"Open http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
