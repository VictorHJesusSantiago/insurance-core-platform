"""Permission, broker isolation, personal-data presentation, and audit checks."""

from __future__ import annotations

import json
import unittest
from datetime import date, timedelta

from insurance_core.access import authenticate
from insurance_core.models import DomainError
from tests.support import ApplicationCase


class AccessPrivacyTests(ApplicationCase, unittest.TestCase):
    def test_unknown_or_missing_demo_credentials_fail_closed(self) -> None:
        for header in (None, "", "Token operator-demo", "Bearer wrong-secret"):
            with self.subTest(header=header):
                with self.assertRaises(DomainError) as raised:
                    authenticate(header)
                self.assertEqual(raised.exception.status, 401)
        operator = authenticate("Bearer operator-demo")
        self.assertEqual(operator.role, "operator")
        self.assertIn("policy.issue", operator.scopes)
        self.assertNotIn("root", operator.scopes)

    def test_permissions_block_roles_from_administering_products_or_deciding_claims(self) -> None:
        product = {
            "id": "second-demo", "name": "Second Synthetic Product", "line": "property", "currency": "USD",
            "base_rate": 0.004, "deductible_min": 1000,
            "coverages": [{"name": "Building", "limit_amount": 100000, "rate_factor": 0.1, "required": True}],
        }
        self.must_fail(403, lambda: self.call("POST", "/api/products", product, token="broker-north-demo"))
        self.must_fail(403, lambda: self.call("POST", "/api/reinsurance", {
            "id": "no-broker-treaty", "name": "Unauthorized treaty", "treaty_type": "quota_share",
            "attachment": 0, "limit_amount": 100000, "share": 0.2,
        }, token="broker-north-demo"))
        self.must_fail(403, lambda: self.call("GET", "/api/audit", token="actuary-demo"))
        self.must_fail(403, lambda: self.call("GET", "/api/adjuster-tasks", token="support-demo"))

    def test_security_catalog_exposes_role_scopes_but_never_demo_tokens(self) -> None:
        _, roles, _ = self.call("GET", "/api/security/roles", token="operator-demo")
        serialized = json.dumps(roles)
        self.assertNotIn("operator-demo", serialized)
        self.assertNotIn("broker-north-demo", serialized)
        operator = next(item for item in roles if item["role"] == "operator")
        self.assertIn("claim.decide", operator["scopes"])
        broker = next(item for item in roles if item["role"] == "broker")
        self.assertIn("proposal.create", broker["scopes"])
        self.assertNotIn("policy.issue", broker["scopes"])

    def test_broker_scoping_is_applied_to_lists_and_individual_resources(self) -> None:
        _, north_proposals, _ = self.call("GET", "/api/proposals", token="broker-north-demo")
        self.assertTrue(any(item["id"] == "prop_demo_draft" for item in north_proposals))
        _, south_proposals, _ = self.call("GET", "/api/proposals", token="broker-south-demo")
        self.assertEqual(south_proposals, [])
        _, north_policies, _ = self.call("GET", "/api/policies", token="broker-north-demo")
        self.assertTrue(any(item["id"] == "pol_demo_active" for item in north_policies))
        _, south_policies, _ = self.call("GET", "/api/policies", token="broker-south-demo")
        self.assertEqual(south_policies, [])
        self.must_fail(404, lambda: self.call(
            "GET", "/api/policies/pol_demo_active", token="broker-south-demo"
        ))

        _, broker_quote, _ = self.call("POST", "/api/proposals/prop_demo_draft/quote", token="broker-north-demo")
        self.assertEqual(broker_quote["decision"], "APPROVED")
        self.must_fail(404, lambda: self.call(
            "GET", "/api/proposals/prop_demo_draft", token="broker-south-demo"
        ))
        self.assertEqual(broker_quote["proposal_id"], "prop_demo_draft")
        self.must_fail(404, lambda: self.call(
            "POST", "/api/claims", {
                "policy_id": "pol_demo_active", "loss_date": (date.today() - timedelta(days=2)).isoformat(), "reported_amount": 100,
                "description": "Out-of-tenant synthetic loss",
            }, token="broker-south-demo"
        ))

    def test_pii_is_masked_in_responses_for_roles_without_customer_permission(self) -> None:
        _, public_record, _ = self.call("GET", "/api/proposals/prop_demo_draft", token="broker-north-demo")
        self.assertIn("***@example.test", public_record["customer_email"])
        self.assertEqual(public_record["customer_phone"], "[REDACTED]")
        self.assertTrue(public_record["customer_tax_id"].endswith("0001"))
        self.assertTrue(public_record["customer_name"].startswith("Insured "))
        _, private_record, _ = self.call("GET", "/api/proposals/prop_demo_draft", token="operator-demo")
        self.assertEqual(private_record["customer_email"], "samira@example.test")
        self.assertEqual(private_record["customer_phone"], "+1 555 010 0101")
        self.assertEqual(private_record["customer_tax_id"], "SYNTH-0001")

    def test_broker_cannot_attach_documents_to_another_channel_claim(self) -> None:
        _, claim, _ = self.call("POST", "/api/claims", {
            "policy_id": "pol_demo_active", "loss_date": (date.today() - timedelta(days=2)).isoformat(), "reported_amount": 150,
            "description": "Synthetic ownership check",
        })
        _, broker_claim, _ = self.call("GET", f"/api/claims/{claim['id']}", token="broker-north-demo")
        self.assertNotIn("reserves", broker_claim)
        self.assertNotIn("tasks", broker_claim)
        self.assertNotIn("fraud_signals", broker_claim)
        payload = {"claim_id": claim["id"], "name": "evidence.txt", "media_type": "text/plain",
                   "content": "synthetic evidence", "byte_size": 18}
        self.must_fail(404, lambda: self.call("POST", "/api/documents", payload, token="broker-south-demo"))
        _, attached, _ = self.call("POST", "/api/documents", payload, token="broker-north-demo")
        self.assertEqual(attached["claim_id"], claim["id"])

    def test_audit_events_redact_free_text_and_keep_useful_versions(self) -> None:
        _, proposal, _ = self.call("POST", "/api/proposals", self.proposal_payload(72))
        _, quote, _ = self.call("POST", f"/api/proposals/{proposal['id']}/quote")
        rationale_with_email = "Review completed; contact privacy@example.test for supporting details."
        self.call("POST", f"/api/quotes/{quote['id']}/decision", {
            "decision": "APPROVED", "rationale": rationale_with_email,
        }, token="underwriter-demo")
        _, events, _ = self.call("GET", "/api/audit")
        encoded = json.dumps(events, ensure_ascii=False)
        self.assertNotIn("privacy@example.test", encoded)
        decision_event = next(event for event in events if event["action"] == "quote.manual_decision")
        self.assertEqual(decision_event["details"]["rationale"], "[REDACTED]")
        self.assertEqual(decision_event["details"]["rule_version"], "demo-underwriting-2026.1")
        self.assertEqual(decision_event["actor"], "uw-demo")

    def test_mutations_require_idempotency_and_mismatched_body_is_rejected(self) -> None:
        principal = self.principal()
        with self.assertRaises(DomainError) as missing:
            self.app.mutate(principal, "/api/proposals/prop_demo_draft/quote", None, {},
                            lambda connection: (201, {"id": "unused"}))
        self.assertEqual(missing.exception.code, "idempotency_key_required")
        self.call("POST", "/api/proposals/prop_demo_draft/quote", {}, key="stable-quote-request-01")
        with self.assertRaises(DomainError) as mismatch:
            self.call("POST", "/api/proposals/prop_demo_draft/quote", {"changed": True},
                      key="stable-quote-request-01")
        self.assertEqual(mismatch.exception.status, 409)
        self.assertEqual(mismatch.exception.code, "idempotency_conflict")


if __name__ == "__main__":
    unittest.main()
