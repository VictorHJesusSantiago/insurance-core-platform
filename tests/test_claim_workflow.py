"""Claim intake, analysis, human decision, evidence, reserve, and settlement tests."""

from __future__ import annotations

import unittest
from datetime import date, timedelta

from tests.support import ApplicationCase


class ClaimWorkflowTests(ApplicationCase, unittest.TestCase):
    def report(self, amount: float = 5000) -> dict:
        loss_date = date.fromisoformat(date.today().isoformat()) - timedelta(days=2)
        status, claim, _ = self.call("POST", "/api/claims", {
            "policy_id": "pol_demo_active",
            "loss_date": loss_date.isoformat(),
            "reported_amount": amount,
            "description": "Synthetic water damage in a sample insured home.",
        })
        self.assertEqual(status, 201)
        return claim

    def test_complete_claim_lifecycle_stores_versions_factors_and_simulated_payment(self) -> None:
        claim = self.report(5000)
        self.assertEqual(claim["state"], "REPORTED")
        self.assertEqual(claim["rule_version"], "demo-claims-2026.1")
        self.assertEqual(len(claim["tasks"]), 1)
        self.assertEqual(claim["tasks"][0]["state"], "OPEN")
        self.assertEqual(sum(item["amount"] for item in claim["reserves"]), 5000)

        _, analyzed, _ = self.call("POST", f"/api/claims/{claim['id']}/analyze", {
            "notes": "Evidence is synthetic and ready for human review."
        }, token="adjuster-demo")
        self.assertEqual(analyzed["state"], "UNDER_REVIEW")
        self.assertEqual(analyzed["analysis"]["rule_version"], "demo-claims-2026.1")
        self.assertTrue(analyzed["analysis"]["manual_decision_required"])
        self.assertIn("coverage_window", {item["code"] for item in analyzed["analysis"]["factors"]})
        self.assertIn("fraud_indicators", {item["code"] for item in analyzed["analysis"]["factors"]})
        self.assertTrue(any(item["signal_code"] == "ROUND_AMOUNT" for item in analyzed["fraud_signals"]))

        task = analyzed["tasks"][0]
        _, task_result, _ = self.call("PATCH", f"/api/adjuster-tasks/{task['id']}", {
            "state": "IN_PROGRESS", "assigned_to": "adjuster-demo", "notes": "Evidence checked."
        }, token="adjuster-demo")
        self.assertEqual(task_result["state"], "IN_PROGRESS")
        self.assertEqual(task_result["assigned_to"], "adjuster-demo")

        content = "Synthetic repair invoice sample"
        _, document, _ = self.call("POST", "/api/documents", {
            "claim_id": claim["id"], "name": "repair-note.txt", "media_type": "text/plain",
            "content": content, "byte_size": len(content.encode("utf-8")),
        }, token="adjuster-demo")
        self.assertFalse(document["content_retained"])
        self.assertEqual(len(document["checksum"]), 64)
        _, documents, _ = self.call("GET", f"/api/documents?claim_id={claim['id']}", token="adjuster-demo")
        self.assertEqual(documents[0]["id"], document["id"])
        self.assertNotIn("content", documents[0])
        _, detail, _ = self.call("GET", f"/api/documents/{document['id']}", token="adjuster-demo")
        self.assertFalse(detail["content_retained"])
        self.assertEqual(detail["checksum"], document["checksum"])
        unsafe_name = {"claim_id": claim["id"], "name": "../outside.txt", "media_type": "text/plain",
                       "content": "synthetic", "byte_size": 9}
        self.must_fail(422, lambda: self.call("POST", "/api/documents", unsafe_name, token="adjuster-demo"))

        _, informational, _ = self.call("POST", f"/api/claims/{claim['id']}/decision", {
            "decision": "NEEDS_INFORMATION", "rationale": "A second repair estimate is required."
        }, token="adjuster-demo")
        self.assertEqual(informational["state"], "NEEDS_INFORMATION")
        self.must_fail(409, lambda: self.call(
            "POST", f"/api/claims/{claim['id']}/simulate-payment", token="adjuster-demo"
        ))

        _, second_review, _ = self.call("POST", f"/api/claims/{claim['id']}/analyze", {
            "notes": "Requested estimate has been represented by synthetic evidence."
        }, token="adjuster-demo")
        self.assertEqual(second_review["state"], "UNDER_REVIEW")
        _, approved, _ = self.call("POST", f"/api/claims/{claim['id']}/decision", {
            "decision": "APPROVED", "approved_amount": 4000,
            "rationale": "Human review confirms partial coverage for the synthetic scenario.",
        }, token="adjuster-demo")
        self.assertEqual(approved["state"], "APPROVED")
        self.assertEqual(approved["approved_amount"], 4000)
        self.assertAlmostEqual(sum(item["amount"] for item in approved["reserves"]), 4000)

        _, paid, _ = self.call("POST", f"/api/claims/{claim['id']}/simulate-payment", token="adjuster-demo")
        self.assertEqual(paid["state"], "PAYMENT_SIMULATED")
        self.assertEqual(paid["status"], "SIMULATED")
        _, closed, _ = self.call("POST", f"/api/claims/{claim['id']}/close", {
            "closure_note": "Payment reference reconciled with local simulator."
        }, token="adjuster-demo")
        self.assertEqual(closed["state"], "CLOSED")
        self.assertEqual(closed["tasks"][0]["state"], "COMPLETED")
        self.assertEqual(closed["payments"][0]["status"], "SIMULATED")
        self.must_fail(409, lambda: self.call("POST", f"/api/claims/{claim['id']}/close", {
            "closure_note": "A closed claim cannot be closed twice."
        }, token="adjuster-demo"))

    def test_claim_denial_releases_reserve_and_has_no_payment_path(self) -> None:
        claim = self.report(1200)
        self.call("POST", f"/api/claims/{claim['id']}/analyze", {}, token="adjuster-demo")
        _, denied, _ = self.call("POST", f"/api/claims/{claim['id']}/decision", {
            "decision": "DENIED", "rationale": "Coverage exclusion confirmed by a human reviewer."
        }, token="adjuster-demo")
        self.assertEqual(denied["state"], "DENIED")
        self.assertAlmostEqual(sum(item["amount"] for item in denied["reserves"]), 0)
        self.must_fail(409, lambda: self.call(
            "POST", f"/api/claims/{claim['id']}/simulate-payment", token="adjuster-demo"
        ))
        _, closed, _ = self.call("POST", f"/api/claims/{claim['id']}/close", {
            "closure_note": "Denied claim reviewed and closed."
        }, token="adjuster-demo")
        self.assertEqual(closed["state"], "CLOSED")
        self.assertEqual(closed["payments"], [])

    def test_role_checks_and_state_changes_guard_claim_operations(self) -> None:
        claim = self.report(700)
        self.must_fail(403, lambda: self.call("POST", f"/api/claims/{claim['id']}/analyze", {}, token="support-demo"))
        self.must_fail(403, lambda: self.call("POST", f"/api/claims/{claim['id']}/decision", {
            "decision": "APPROVED", "approved_amount": 400,
            "rationale": "Support cannot decide claims."
        }, token="support-demo"))
        self.must_fail(409, lambda: self.call("POST", f"/api/claims/{claim['id']}/decision", {
            "decision": "APPROVED", "approved_amount": 400,
            "rationale": "Claim must first enter review."
        }))
        self.call("POST", f"/api/claims/{claim['id']}/analyze", {}, token="adjuster-demo")
        self.must_fail(422, lambda: self.call("POST", f"/api/claims/{claim['id']}/decision", {
            "decision": "APPROVED", "approved_amount": 701,
            "rationale": "Amount cannot exceed amount reported."
        }, token="adjuster-demo"))

    def test_loss_date_and_document_metadata_are_validated(self) -> None:
        self.must_fail(422, lambda: self.call("POST", "/api/claims", {
            "policy_id": "pol_demo_active", "loss_date": "not-a-date", "reported_amount": 50,
            "description": "Bad date test",
        }))
        self.must_fail(422, lambda: self.call("POST", "/api/claims", {
            "policy_id": "pol_demo_active", "loss_date": "2001-01-01", "reported_amount": 50,
            "description": "Outside coverage test",
        }))
        claim = self.report(1000)
        self.must_fail(415, lambda: self.call("POST", "/api/documents", {
            "claim_id": claim["id"], "name": "script.html", "media_type": "text/html",
            "content": "<script>alert(1)</script>", "byte_size": 25,
        }, token="adjuster-demo"))
        self.must_fail(422, lambda: self.call("POST", "/api/documents", {
            "claim_id": claim["id"], "name": "empty.txt", "media_type": "text/plain",
            "content": "", "byte_size": 0,
        }, token="adjuster-demo"))
        self.must_fail(422, lambda: self.call("POST", "/api/documents", {
            "claim_id": claim["id"], "name": "wrong-size.txt", "media_type": "text/plain",
            "content": "abc", "byte_size": 100,
        }, token="adjuster-demo"))


if __name__ == "__main__":
    unittest.main()
