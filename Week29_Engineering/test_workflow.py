import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("WORKFLOW_HMAC_KEY", "11" * 32)

from core import Store, WorkflowError, example_documents


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "test.sqlite"
        self.store = Store(self.path)
        self.store.seed()

    def tearDown(self):
        self.temp.cleanup()

    def pending(self, employee="A", expense="X"):
        flow = self.store.create(f"Can Employee {employee} approve Expense {expense} under the current policy?")
        return self.store.resume(flow["id"])

    def approve(self, flow, **kwargs):
        args = {"actor": "reviewer-1", "decision": "approve", "reason": "Evidence reviewed.",
                "expected_revision": flow["revision"], "binding": flow["review_binding"]}
        args.update(kwargs)
        return self.store.review(flow["id"], **args)

    def new_policy(self, limit=900, version=3, doc_id="approval-policy"):
        doc = copy.deepcopy(example_documents()[-1])
        doc.update(id=doc_id, version=version)
        doc["content"]["limits"]["manager"] = limit
        return self.store.ingest(doc, "admin")

    def test_human_rejection_terminal(self):
        flow = self.pending()
        rejected = self.approve(flow, decision="reject")
        self.assertEqual(rejected["state"], "REJECTED")
        self.assertNotIn("published", self.store.resume(flow["id"]))

    def test_reviewer_cannot_edit_conclusion(self):
        flow = self.pending()
        with self.assertRaisesRegex(WorkflowError, "edits are disabled"):
            self.approve(flow, decision="edit", edited="Approved anyway.")
        self.assertEqual(self.store.get(flow["id"])["draft"], flow["draft"])

    def test_unauthorized_reviewer(self):
        with self.assertRaises(WorkflowError):
            self.approve(self.pending(), actor="user")

    def test_illegal_transition(self):
        flow = self.pending()
        with self.assertRaises(WorkflowError):
            self.store.move(flow, "COMPLETE", "bypass")

    def test_replay_approval(self):
        flow = self.pending()
        self.approve(flow)
        with self.assertRaises(WorkflowError):
            self.approve(flow)

    def test_happy_path_three_hops(self):
        flow = self.pending("B")
        self.assertTrue(flow["facts"]["eligible"])
        self.assertEqual([hop["depends_on"] for hop in flow["hops"]], [[], [1], [1, 2]])
        self.approve(flow)
        final = self.store.resume(flow["id"])
        self.assertEqual(final["state"], "COMPLETE")

    def test_update_invalidates_pending_review(self):
        flow = self.pending()
        self.new_policy()
        with self.assertRaises(WorkflowError):
            self.approve(flow)
        fresh = self.store.resume(flow["id"])
        self.assertEqual(fresh["facts"]["limit"], 900)

    def test_state_tampering(self):
        flow = self.pending()
        with self.store.connect() as db:
            raw = json.loads(db.execute("SELECT body FROM flows WHERE id=?", (flow["id"],)).fetchone()[0])
            raw["state"] = "COMPLETE"
            db.execute("UPDATE flows SET body=? WHERE id=?", (json.dumps(raw), flow["id"]))
        with self.assertRaisesRegex(WorkflowError, "integrity"):
            self.store.resume(flow["id"])

    def test_document_tampering(self):
        with self.store.connect() as db:
            db.execute("UPDATE docs SET body=replace(body,'1000','9999') WHERE version=2")
        flow = self.pending()
        self.assertEqual(flow["state"], "FAILED")
        self.assertIn("integrity", flow["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
