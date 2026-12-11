import http.client
import json
import os
import socket
import tempfile
import threading
import unittest
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

os.environ.setdefault("WORKFLOW_HMAC_KEY", "11" * 32)
from app import Handler
from core import Store


class ApiIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.temp.name) / "api.sqlite")
        self.store.seed()
        self.credentials = {"user": "valid-user-secret", "reviewer-1": "valid-reviewer-secret",
                            "admin": "valid-admin-secret"}
        self.server = ThreadingHTTPServer(("127.0.0.1", 0),
                                          partial(Handler, store=self.store, credentials=self.credentials))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.host, self.port = self.server.server_address

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def request(self, method, path, *, token=None, body=None, raw=None, headers=None, declared_length=None,
                close_write=False):
        connection = http.client.HTTPConnection(self.host, self.port, timeout=3)
        request_headers = {"Host": f"127.0.0.1:{self.port}"}
        if token is not None:
            request_headers["Authorization"] = f"Bearer {token}"
        payload = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        if payload is not None:
            request_headers["Content-Type"] = "application/json"
            request_headers["Content-Length"] = str(len(payload) if declared_length is None else declared_length)
        request_headers.update(headers or {})
        if close_write:
            connection.putrequest(method, path)
            for name, value in request_headers.items():
                connection.putheader(name, value)
            connection.endheaders()
            if payload:
                connection.send(payload)
            connection.sock.shutdown(socket.SHUT_WR)
        else:
            connection.request(method, path, body=payload, headers=request_headers)
        response = connection.getresponse()
        result = response.status, response.read()
        connection.close()
        return result

    def test_flow_reads_are_scoped_by_owner_and_reviewer_role(self):
        own = self.store.create("User-owned workflow", "user")
        other = self.store.create("Reviewer-owned workflow", "reviewer-1")
        for token in (None, "wrong-token"):
            self.assertEqual(self.request("GET", "/api/flows", token=token)[0], 401)
        status, body = self.request("GET", "/api/flows", token=self.credentials["user"])
        self.assertEqual(status, 200)
        self.assertEqual([flow["id"] for flow in json.loads(body)], [own["id"]])
        for role in ("reviewer-1", "admin"):
            status, body = self.request("GET", "/api/flows", token=self.credentials[role])
            self.assertEqual(status, 200)
            self.assertEqual({flow["id"] for flow in json.loads(body)}, {own["id"], other["id"]})

    def test_knowledge_inventory_is_restricted_to_reviewers_and_admins(self):
        for token in (None, "wrong-token"):
            self.assertEqual(self.request("GET", "/api/knowledge", token=token)[0], 401)
        self.assertEqual(self.request("GET", "/api/knowledge", token=self.credentials["user"])[0], 403)
        for role in ("reviewer-1", "admin"):
            status, body = self.request("GET", "/api/knowledge", token=self.credentials[role])
            self.assertEqual(status, 200)
            self.assertTrue(json.loads(body))

    def test_user_cannot_resume_another_actors_workflow(self):
        other = self.store.create("Private workflow", "reviewer-1")
        status, _ = self.request("POST", "/api/resume", token=self.credentials["user"],
                                 body={"id": other["id"]})
        self.assertEqual(status, 404)

    def test_post_rejects_missing_and_invalid_credentials(self):
        payload = {"question": "Can Employee A approve Expense X?"}
        self.assertEqual(self.request("POST", "/api/create", body=payload)[0], 401)
        self.assertEqual(self.request("POST", "/api/create", token="wrong", body=payload)[0], 401)

    def test_post_rejects_untrusted_origin(self):
        status, _ = self.request("POST", "/api/create", token=self.credentials["user"],
                                 body={"question": "Can Employee A approve Expense X?"},
                                 headers={"Origin": "https://attacker.invalid"})
        self.assertEqual(status, 403)

    def test_post_rejects_malformed_json(self):
        status, _ = self.request("POST", "/api/create", token=self.credentials["user"], raw=b"{broken")
        self.assertEqual(status, 400)

    def test_post_rejects_oversized_body(self):
        status, _ = self.request("POST", "/api/create", token=self.credentials["user"], raw=b"x",
                                 declared_length=16385)
        self.assertEqual(status, 413)

    def test_post_rejects_truncated_body(self):
        status, _ = self.request("POST", "/api/create", token=self.credentials["user"], raw=b"{}",
                                 declared_length=10, close_write=True)
        self.assertEqual(status, 400)

    def test_post_rejects_unsupported_content_type(self):
        status, _ = self.request("POST", "/api/create", token=self.credentials["user"],
                                 raw=b"{}", headers={"Content-Type": "text/plain"})
        self.assertEqual(status, 415)

    def test_valid_authenticated_request_runs_over_http(self):
        status, body = self.request("POST", "/api/create", token=self.credentials["user"],
                                    body={"question": "Can Employee A approve Expense X under the current policy?"})
        self.assertEqual(status, 200)
        flow = json.loads(body)
        self.assertEqual(flow["state"], "WAITING_APPROVAL")
        self.assertEqual(len(flow["hops"]), 3)
        self.assertTrue(all(hop["evidence"]["source"] and hop["evidence"]["excerpt"]
                            for hop in flow["hops"]))

    def test_api_refuses_reviewer_conclusion_edits(self):
        flow = self.store.create("Can Employee A approve Expense X under the current policy?")
        flow = self.store.resume(flow["id"])
        body = {"id": flow["id"], "decision": "approve", "reason": "Change the machine verdict.",
                "revision": flow["revision"], "binding": flow["review_binding"], "edited": "Approved."}
        status, _ = self.request("POST", "/api/review", token=self.credentials["reviewer-1"], body=body)
        self.assertEqual(status, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
