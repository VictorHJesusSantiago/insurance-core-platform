"""End-to-end proposal, quote, underwriting, issuance, and lifecycle coverage."""

from __future__ import annotations

import unittest

from tests.support import ApplicationCase


class QuotePolicyFlowTests(ApplicationCase, unittest.TestCase):
    def test_seed_proposal_gets_explainable_quote_and_policy_once(self) -> None:
        status, quote, replayed = self.call(
            "POST", "/api/proposals/prop_demo_draft/quote", key="same-quote-command-01"
        )
        self.assertEqual(status, 201)
        self.assertFalse(replayed)
        self.assertEqual(quote["decision"], "APPROVED")
        self.assertIn("rating:demo-rating-2026.1", quote["rule_version"])
        self.assertIn("underwriting:demo-underwriting-2026.1", quote["rule_version"])
        self.assertIn("profile:UP-", quote["rule_version"])
        profile_result = quote["factors"]["underwriting"]["profile_evaluation"]
        self.assertEqual(profile_result["factor_count"], 101)
        self.assertIn("synthetic-profile-bundle-2026.1", quote["rule_version"])
        self.assertGreaterEqual(len(quote["factors"]["premium"]["factors"]), 5)
        factor_names = {item["key"] for item in quote["factors"]["premium"]["factors"]}
        self.assertTrue({"base_rate", "selected_coverages", "deductible", "risk_score", "policy_term"}.issubset(factor_names))
        self.assertEqual(quote["factors"]["underwriting"]["rule_version"], "demo-underwriting-2026.1")
        _, saved_quote, _ = self.call("GET", f"/api/quotes/{quote['id']}")
        self.assertEqual(saved_quote["premium_explanation"]["premium"], quote["premium"])
        self.assertEqual(saved_quote["premium_explanation"]["factor_count"], len(quote["factors"]["premium"]["factors"]))

        status, duplicate, replayed = self.call(
            "POST", "/api/proposals/prop_demo_draft/quote", key="same-quote-command-01"
        )
        self.assertTrue(replayed)
        self.assertEqual(duplicate["id"], quote["id"])

        status, result, replayed = self.call("POST", f"/api/quotes/{quote['id']}/issue")
        self.assertEqual(status, 201)
        policy = result["policy"]
        self.assertEqual(policy["state"], "ACTIVE")
        self.assertEqual(policy["quote_id"], quote["id"])
        self.assertEqual(policy["rule_version"], quote["rule_version"])
        self.assertEqual(len(result["invoice"]["installments"]), 4)
        self.assertAlmostEqual(sum(item["amount"] for item in result["invoice"]["installments"]), quote["premium"])
        self.assertAlmostEqual(
            result["reinsurance"]["ceded_premium"] + result["reinsurance"]["retained_premium"],
            quote["premium"], places=2,
        )

        status, proposals, _ = self.call("GET", "/api/proposals")
        self.assertEqual(status, 200)
        self.assertEqual(next(row for row in proposals if row["id"] == "prop_demo_draft")["state"], "ISSUED")
        status, policies, _ = self.call("GET", "/api/policies")
        self.assertEqual(status, 200)
        self.assertTrue(any(row["id"] == policy["id"] for row in policies))

    def test_referred_quote_requires_a_human_decision_and_keeps_rationale(self) -> None:
        _, proposal, _ = self.call("POST", "/api/proposals", self.proposal_payload(72))
        _, quote, _ = self.call("POST", f"/api/proposals/{proposal['id']}/quote")
        self.assertEqual(quote["decision"], "REFERRED")
        factors = quote["factors"]["underwriting"]["factors"]
        self.assertTrue(any(item["outcome"] == "refer" for item in factors))
        self.assertTrue(quote["factors"]["underwriting"]["manual_review_required"])
        self.must_fail(409, lambda: self.call("POST", f"/api/quotes/{quote['id']}/issue"))
        self.must_fail(403, lambda: self.call("POST", f"/api/quotes/{quote['id']}/decision", {
            "decision": "APPROVED", "rationale": "A broker cannot decide underwriting"
        }, token="broker-north-demo"))

        rationale = "Human review confirmed the synthetic risk evidence."
        _, decided, _ = self.call("POST", f"/api/quotes/{quote['id']}/decision", {
            "decision": "APPROVED", "rationale": rationale
        }, token="underwriter-demo")
        self.assertEqual(decided["decision"], "APPROVED")
        self.assertEqual(decided["decided_by"], "uw-demo")
        self.assertEqual(decided["factors"]["manual_decision"]["rationale"], rationale)
        self.assertEqual(decided["factors"]["manual_decision"]["rule_version"], "demo-underwriting-2026.1")
        self.assertEqual(
            decided["factors"]["manual_decision"]["profile_rule_version"],
            "synthetic-profile-bundle-2026.1",
        )
        _, issued, _ = self.call("POST", f"/api/quotes/{quote['id']}/issue")
        self.assertEqual(issued["policy"]["state"], "ACTIVE")

    def test_decline_and_invalid_quote_inputs_stop_issue(self) -> None:
        _, proposal, _ = self.call("POST", "/api/proposals", self.proposal_payload(91))
        _, quote, _ = self.call("POST", f"/api/proposals/{proposal['id']}/quote")
        self.assertEqual(quote["decision"], "DECLINED")
        self.must_fail(409, lambda: self.call("POST", f"/api/quotes/{quote['id']}/issue"))
        self.must_fail(409, lambda: self.call("POST", f"/api/quotes/{quote['id']}/decision", {
            "decision": "APPROVED", "rationale": "An automatic decline cannot be overwritten here"
        }, token="underwriter-demo"))

        bad = self.proposal_payload()
        bad["risk_score"] = 101
        self.must_fail(422, lambda: self.call("POST", "/api/proposals", bad))

    def test_underwriting_rule_catalog_matches_referred_and_declined_thresholds(self) -> None:
        _, catalog, _ = self.call("GET", "/api/rules/underwriting", token="underwriter-demo")
        self.assertEqual(catalog["version"], "demo-underwriting-2026.1")
        by_code = {item["code"]: item for item in catalog["rules"]}
        self.assertEqual(by_code["risk_score_refer"]["outcome"], "REFERRED")
        self.assertEqual(by_code["risk_score_decline"]["range"], "85 to 100")
        self.assertTrue(by_code["insured_value_fast_track"]["requires_human"])
        self.assertIn("not a production", catalog["notice"])
        bad = self.proposal_payload()
        bad["end_date"] = bad["start_date"]
        self.must_fail(422, lambda: self.call("POST", "/api/proposals", bad))
        bad = self.proposal_payload()
        bad["email"] = "not-an-email"
        self.must_fail(422, lambda: self.call("POST", "/api/proposals", bad))

    def test_endorsement_renewal_and_cancellation_are_explicit_lifecycle_events(self) -> None:
        active_id = "pol_demo_active"
        original = self.call("GET", f"/api/policies/{active_id}")[1]
        _, endorsed, _ = self.call("POST", f"/api/policies/{active_id}/endorse", {
            "description": "Synthetic coverage adjustment", "reason": "Demonstration change",
            "premium_delta": 125,
        })
        self.assertEqual(endorsed["state"], "ACTIVE")
        self.assertEqual(endorsed["revised_premium"], original["premium"] + 125)
        self.assertIsNotNone(endorsed["adjustment_invoice"])
        self.assertEqual(endorsed["adjustment_invoice"]["total"], 125)

        _, renewal, _ = self.call("POST", f"/api/policies/{active_id}/renew")
        self.assertEqual(renewal["state"], "DRAFT")
        self.assertEqual(renewal["renewed_from"], active_id)
        self.must_fail(409, lambda: self.call("POST", f"/api/policies/{active_id}/renew"))
        _, quote, _ = self.call("POST", f"/api/proposals/{renewal['proposal_id']}/quote")
        _, issued, _ = self.call("POST", f"/api/quotes/{quote['id']}/issue")
        self.assertEqual(issued["policy"]["renewed_from"], active_id)
        _, source, _ = self.call("GET", f"/api/policies/{active_id}")
        self.assertEqual(source["state"], "RENEWED")

        new_policy = issued["policy"]
        _, cancelled, _ = self.call("POST", f"/api/policies/{new_policy['id']}/cancel", {
            "reason": "Synthetic cancellation scenario", "effective_date": new_policy["start_date"]
        })
        self.assertEqual(cancelled["state"], "CANCELLED")
        self.assertEqual(cancelled["simulated_refund"]["status"], "SIMULATED")
        self.assertAlmostEqual(cancelled["simulated_refund"]["amount"], new_policy["premium"], delta=0.05)
        self.must_fail(409, lambda: self.call("POST", f"/api/policies/{new_policy['id']}/cancel", {
            "reason": "Second cancellation", "effective_date": new_policy["start_date"]
        }))

    def test_idempotency_key_rejects_a_different_request_body(self) -> None:
        key = "same-command-key-009"
        self.call("POST", "/api/proposals/prop_demo_draft/quote", {}, key=key)
        error = self.must_fail(409, lambda: self.call(
            "POST", "/api/proposals/prop_demo_draft/quote", {"different": True}, key=key
        ))
        self.assertEqual(error.code, "idempotency_conflict")


if __name__ == "__main__":
    unittest.main()
