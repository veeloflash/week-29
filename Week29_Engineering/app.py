"""Week 29 local review application, using only the Python standard library."""
import argparse
import json
import secrets
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from core import Store, WorkflowError

ROOT = Path(__file__).resolve().parent
MAX_BODY = 16384


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, store, credentials, **kwargs):
        self.store, self.credentials = store, credentials
        super().__init__(*args, **kwargs)

    def send_json(self, status, value):
        body = json.dumps(value).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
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
        return next((role for role, key in self.credentials.items()
                     if secrets.compare_digest(key, token)), None)

    @staticmethod
    def can_view_all_flows(actor):
        return actor in {"reviewer-1", "reviewer-2", "admin"}

    def owns_flow_or_can_review(self, actor, workflow_id):
        if self.can_view_all_flows(actor):
            return True
        try:
            return self.store.get(workflow_id).get("created_by") == actor
        except WorkflowError:
            return False

    def do_GET(self):
        actor = self.authenticate() if self.path.startswith("/api/") else None
        if self.path.startswith("/api/") and actor is None:
            self.send_json(401, {"error": "A valid Bearer token is required."})
            return
        try:
            if self.path == "/":
                body = (ROOT / "index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
            elif self.path == "/api/flows":
                flows = self.store.list_flows()
                if not self.can_view_all_flows(actor):
                    flows = [flow for flow in flows if flow.get("created_by") == actor]
                self.send_json(200, flows)
            elif self.path == "/api/knowledge":
                if actor not in {"reviewer-1", "reviewer-2", "admin"}:
                    self.send_json(403, {"error": "Knowledge inventory is restricted to reviewers and admins."})
                    return
                self.send_json(200, self.store.inventory())
            else:
                self.send_json(404, {"error": "Page not found."})
        except WorkflowError as error:
            self.send_json(409, {"error": str(error)})

    def do_POST(self):
        actor = self.authenticate()
        if actor is None:
            self.send_json(401, {"error": "A valid Bearer token is required."})
            return
        host = self.headers.get("Host", "")
        if host not in {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}:
            self.send_json(403, {"error": "Unrecognized host."})
            return
        origin = self.headers.get("Origin")
        if origin and origin != f"http://{host}":
            self.send_json(403, {"error": "Cross-origin requests are blocked."})
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Send JSON."})
            return
        if self.headers.get("Transfer-Encoding") is not None:
            self.send_json(400, {"error": "Transfer-Encoding is not supported."})
            return
        try:
            size = int(self.headers.get("Content-Length", ""))
        except (ValueError, TypeError):
            self.send_json(400, {"error": "A valid Content-Length is required."})
            return
        if size <= 0:
            self.send_json(400, {"error": "Request body is required."})
            return
        if size > MAX_BODY:
            self.send_json(413, {"error": "Request body is too large."})
            return
        try:
            raw = self.rfile.read(size)
            if len(raw) != size:
                self.send_json(400, {"error": "Incomplete request body."})
                return
            value = json.loads(raw)
            if not isinstance(value, dict):
                self.send_json(400, {"error": "Expected a JSON object."})
                return
            if self.path == "/api/create":
                flow = self.store.create(value["question"], actor)
                result = self.store.resume(flow["id"], actor)
            elif self.path == "/api/resume":
                if not self.owns_flow_or_can_review(actor, value["id"]):
                    self.send_json(404, {"error": "Workflow not found."})
                    return
                result = self.store.resume(value["id"], actor)
            elif self.path == "/api/review":
                if "edited" in value:
                    self.send_json(400, {"error": "Reviewer edits are disabled."})
                    return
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
