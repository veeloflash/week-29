import os
os.environ.setdefault("WORKFLOW_HMAC_KEY", "11" * 32)

import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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

    def test_happy_path_three_hops(self):
        flow = self.pending("B")
        self.assertTrue(flow["facts"]["eligible"])
        self.assertEqual([hop["depends_on"] for hop in flow["hops"]], [[], [1], [1, 2]])
        self.approve(flow)
        final = self.store.resume(flow["id"])
        self.assertEqual(final["state"], "COMPLETE")
        self.assertEqual(len(final["published"]["evidence"]), 3)

    def test_current_version_changes_verdict(self):
        flow = self.pending()
        self.assertFalse(flow["facts"]["eligible"])
        self.assertEqual(flow["hops"][1]["evidence"]["version"], 2)
        self.assertEqual(flow["facts"]["limit"], 1000)

    def test_reviewer_cannot_edit_conclusion(self):
        flow = self.pending()
        with self.assertRaisesRegex(WorkflowError, "edits are disabled"):
            self.approve(flow, decision="edit", edited="Approved anyway.")
        self.assertEqual(self.store.get(flow["id"])["draft"], flow["draft"])

    def test_human_rejection_terminal(self):
        rejected = self.approve(self.pending(), decision="reject")
        self.assertEqual(rejected["state"], "REJECTED")
        self.assertNotIn("published", self.store.resume(rejected["id"]))

    def test_unauthorized_reviewer(self):
        with self.assertRaises(WorkflowError):
            self.approve(self.pending(), actor="user")

    def test_restart_checkpoint(self):
        flow = self.pending()
        self.store = Store(self.path)
        self.assertEqual(self.store.resume(flow["id"])["hops"], flow["hops"])

    def test_illegal_transition_and_replay(self):
        flow = self.pending()
        with self.assertRaises(WorkflowError):
            self.store.move(flow, "COMPLETE", "bypass")
        self.approve(flow)
        with self.assertRaises(WorkflowError):
            self.approve(flow)

    def test_update_invalidates_review(self):
        flow = self.pending()
        self.new_policy()
        with self.assertRaises(WorkflowError):
            self.approve(flow)
        self.assertEqual(self.store.resume(flow["id"])["facts"]["limit"], 900)

    def test_conflict_and_recovery(self):
        self.new_policy(4000, 1, "competing-policy")
        self.assertEqual(self.pending()["state"], "CONFLICT")

    def test_missing_retrieval_retries(self):
        flow = self.pending("Unknown")
        self.assertEqual(flow["state"], "RETRY_RETRIEVAL")
        self.store.resume(flow["id"])
        self.assertEqual(self.store.resume(flow["id"])["state"], "FAILED")

    def test_bad_update_and_rollback(self):
        self.new_policy(9000)
        self.assertTrue(self.pending()["facts"]["eligible"])
        self.store.rollback("approval-policy", 2, "admin", "Regression found an incorrect limit.")
        self.assertFalse(self.pending()["facts"]["eligible"])

    def test_future_version_not_used(self):
        doc = copy.deepcopy(example_documents()[-1])
        doc.update(version=3, effective_date="2099-01-01")
        self.store.ingest(doc, "admin")
        self.assertEqual(self.pending()["facts"]["limit"], 1000)

    def test_hmac_tamper_detection(self):
        flow = self.pending()
        with self.store.connect() as db:
            db.execute("UPDATE flows SET body=replace(body,'WAITING_APPROVAL','COMPLETE') WHERE id=?", (flow["id"],))
        with self.assertRaisesRegex(WorkflowError, "integrity"):
            self.store.resume(flow["id"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
