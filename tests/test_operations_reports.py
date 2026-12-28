"""Actuarial aggregates, service operations, and product configuration tests."""

from __future__ import annotations

import unittest
from datetime import date, timedelta

from tests.support import ApplicationCase


class OperationsReportsTests(ApplicationCase, unittest.TestCase):
    def test_actuarial_report_aggregates_without_join_multiplication(self) -> None:
        loss_date = (date.today() - timedelta(days=4)).isoformat()
        for amount in (1200, 800):
            self.call("POST", "/api/claims", {
                "policy_id": "pol_demo_active", "loss_date": loss_date,
                "reported_amount": amount, "description": "Separate synthetic sample loss",
            })
        _, report, _ = self.call("GET", "/api/reports/actuarial", token="actuary-demo")
        product = next(item for item in report["products"] if item["product_id"] == "home-basic")
        active_premium = self.call("GET", "/api/policies/pol_demo_active")[1]["premium"]
        self.assertEqual(product["policy_count"], 1)
        self.assertEqual(product["earned_proxy"], active_premium)
        self.assertEqual(product["reported_loss"], 2000)
        self.assertEqual(product["claim_count"], 2)
        self.assertEqual(product["open_reserve"], 2000)
        self.assertAlmostEqual(product["loss_ratio_proxy"], 2000 / active_premium, places=4)
        self.assertIn("not an actuarial", report["notice"])
        self.assertIn("without exposure recognition", report["method"])

    def test_product_configuration_creates_valid_coverage_catalog(self) -> None:
        payload = {
            "id": "condo-sample", "name": "Condominium Demo", "line": "property", "currency": "USD",
            "base_rate": 0.0027, "deductible_min": 250,
            "coverages": [
                {"name": "Shared building", "limit_amount": 800000, "rate_factor": 0.14, "required": True},
                {"name": "Equipment breakdown", "limit_amount": 50000, "rate_factor": 0.06},
            ],
        }
        status, created, _ = self.call("POST", "/api/products", payload)
        self.assertEqual(status, 201)
        self.assertEqual(len(created["coverages"]), 2)
        _, products, _ = self.call("GET", "/api/products")
        condo = next(item for item in products if item["id"] == "condo-sample")
        self.assertEqual(condo["currency"], "USD")
        self.assertEqual(sum(1 for item in condo["coverages"] if item["required"]), 1)
        self.must_fail(409, lambda: self.call("POST", "/api/products", payload))
        bad = {**payload, "id": "invalid-product", "coverages": []}
        self.must_fail(422, lambda: self.call("POST", "/api/products", bad))
        bad = {**payload, "id": "invalid-limit", "coverages": [
            {"name": "Malformed", "limit_amount": 100, "rate_factor": 0}
        ]}
        self.must_fail(422, lambda: self.call("POST", "/api/products", bad))

    def test_publishing_product_version_changes_new_quotes_and_preserves_old_rules(self) -> None:
        _, original_policy, _ = self.call("GET", "/api/policies/pol_demo_active")
        original_version = original_policy["rule_version"]
        updated = {
            "rule_version": "demo-rating-2026.2", "name": "Home Protection Demo v2",
            "base_rate": 0.004, "deductible_min": 750,
            "coverages": [
                {"id": "home-building", "name": "Building v2", "limit_amount": 600000,
                 "rate_factor": 0.12, "required": True},
                {"id": "home-water", "name": "Water extension", "limit_amount": 75000,
                 "rate_factor": 0.07, "required": False},
            ],
        }
        status, product, _ = self.call("PUT", "/api/products/home-basic", updated)
        self.assertEqual(status, 200)
        self.assertEqual(product["rule_version"], "demo-rating-2026.2")
        self.assertEqual(product["name"], "Home Protection Demo v2")
        self.assertEqual(len(product["coverages"]), 4)
        self.assertEqual(len(product["changed_coverages"]), 2)
        _, unchanged_policy, _ = self.call("GET", "/api/policies/pol_demo_active")
        self.assertEqual(unchanged_policy["rule_version"], original_version)

        _, proposal, _ = self.call("POST", "/api/proposals", self.proposal_payload())
        _, quote, _ = self.call("POST", f"/api/proposals/{proposal['id']}/quote")
        self.assertIn("rating:demo-rating-2026.2", quote["rule_version"])
        base_factor = next(item for item in quote["factors"]["premium"]["factors"]
                           if item["key"] == "base_rate")
        self.assertEqual(base_factor["input"], 0.004)
        self.must_fail(422, lambda: self.call("PUT", "/api/products/home-basic", {
            "rule_version": "demo-rating-2026.2", "base_rate": 0.005
        }))
        self.must_fail(422, lambda: self.call("PUT", "/api/products/home-basic", {
            "rule_version": "demo-rating-2026.3", "active": "yes"
        }))

    def test_service_case_is_linked_to_owned_customer_and_has_state_history(self) -> None:
        _, policy, _ = self.call("GET", "/api/policies/pol_demo_active", token="support-demo")
        payload = {
            "customer_id": policy["customer_id"], "policy_id": policy["id"],
            "subject": "Question about a synthetic policy", "category": "coverage_question",
            "priority": "NORMAL", "description": "Please confirm the sample deductible shown in the console.",
        }
        status, case, _ = self.call("POST", "/api/service-cases", payload, token="support-demo")
        self.assertEqual(status, 201)
        self.assertEqual(case["status"], "OPEN")
        _, queue, _ = self.call("GET", "/api/service-cases", token="support-demo")
        self.assertEqual(queue[0]["id"], case["id"])
        self.assertTrue(queue[0]["customer_name"].startswith("Insured "))
        _, resolved, _ = self.call("PATCH", f"/api/service-cases/{case['id']}", {
            "status": "RESOLVED", "owner": "service-demo"
        }, token="support-demo")
        self.assertEqual(resolved["status"], "RESOLVED")
        self.must_fail(409, lambda: self.call("PATCH", f"/api/service-cases/{case['id']}", {
            "status": "OPEN"
        }, token="support-demo"))
        self.must_fail(404, lambda: self.call("POST", "/api/service-cases", {
            **payload, "customer_id": "cus_other_customer"
        }, token="support-demo"))

    def test_broker_service_cases_are_bound_to_broker_policies(self) -> None:
        _, policy, _ = self.call("GET", "/api/policies/pol_demo_active", token="broker-north-demo")
        payload = {
            "customer_id": policy["customer_id"], "policy_id": policy["id"],
            "subject": "Broker follow-up", "category": "general", "description": "Synthetic broker request.",
        }
        _, case, _ = self.call("POST", "/api/service-cases", payload, token="broker-north-demo")
        _, queue, _ = self.call("GET", "/api/service-cases", token="broker-south-demo")
        self.assertEqual(queue, [])
        self.must_fail(404, lambda: self.call(
            "PATCH", f"/api/service-cases/{case['id']}", {"status": "RESOLVED"}, token="broker-south-demo"
        ))
        self.must_fail(422, lambda: self.call("POST", "/api/service-cases", {
            "customer_id": policy["customer_id"], "subject": "Unlinked broker case",
            "category": "general", "description": "Broker must link an owned policy.",
        }, token="broker-north-demo"))

    def test_seed_is_repeatable_and_database_counts_are_stable(self) -> None:
        before = self.database.table_counts()
        from insurance_core.seed import seed_demo
        after = seed_demo(self.database)
        self.assertEqual(before, after)
        self.assertEqual(after["products"], 1)
        self.assertEqual(after["coverages"], 3)
        self.assertEqual(after["policies"], 1)
        self.assertEqual(after["installments"], 4)


if __name__ == "__main__":
    unittest.main()
