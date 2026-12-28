"""Billing schedule arithmetic and local reinsurance simulations."""

from __future__ import annotations

import unittest

from tests.support import ApplicationCase


class BillingReinsuranceTests(ApplicationCase, unittest.TestCase):
    def test_seed_invoice_installments_reconcile_to_invoice_total(self) -> None:
        status, invoices, _ = self.call("GET", "/api/billing/invoices")
        self.assertEqual(status, 200)
        self.assertEqual(len(invoices), 1)
        invoice = invoices[0]
        self.assertEqual(invoice["policy_number"], "ICP-DEMO-0001")
        policy = self.call("GET", "/api/policies/pol_demo_active")[1]
        self.assertEqual(invoice["total"], policy["premium"])
        self.assertEqual(len(invoice["installments"]), 4)
        self.assertEqual([row["sequence"] for row in invoice["installments"]], [1, 2, 3, 4])
        self.assertAlmostEqual(sum(row["amount"] for row in invoice["installments"]), invoice["total"])
        self.assertTrue(all(row["state"] == "OPEN" for row in invoice["installments"]))
        _, detail, _ = self.call("GET", f"/api/billing/invoices/{invoice['id']}")
        self.assertEqual(detail["outstanding_balance"], invoice["total"])
        self.assertEqual(detail["payment_mode"], "local-simulator-only")
        self.must_fail(404, lambda: self.call(
            "GET", f"/api/billing/invoices/{invoice['id']}", token="broker-south-demo"
        ))

    def test_simulated_collection_is_atomic_and_idempotent(self) -> None:
        _, invoices, _ = self.call("GET", "/api/billing/invoices")
        installment_id = invoices[0]["installments"][0]["id"]
        key = "pay-first-installment-0001"
        status, paid, replayed = self.call(
            "POST", f"/api/installments/{installment_id}/pay", key=key
        )
        self.assertEqual(status, 200)
        self.assertFalse(replayed)
        self.assertEqual(paid["state"], "PAID")
        self.assertEqual(paid["payment_status"], "SIMULATED")
        _, same_result, replayed = self.call(
            "POST", f"/api/installments/{installment_id}/pay", key=key
        )
        self.assertTrue(replayed)
        self.assertEqual(same_result["reference"], paid["reference"])
        self.must_fail(409, lambda: self.call("POST", f"/api/installments/{installment_id}/pay"))

        _, refreshed, _ = self.call("GET", "/api/billing/invoices")
        paid_rows = [row for invoice in refreshed for row in invoice["installments"] if row["state"] == "PAID"]
        self.assertEqual(len(paid_rows), 1)
        self.assertEqual(paid_rows[0]["payment_reference"], paid["reference"])
        with self.database.read() as connection:
            payment_rows = connection.execute(
                "SELECT COUNT(*) FROM payment_simulations WHERE installment_id=?", (installment_id,)
            ).fetchone()[0]
        self.assertEqual(payment_rows, 1)
        _, summary, _ = self.call("GET", "/api/reports/billing")
        self.assertEqual(summary["open_installments"], 3)
        self.assertEqual(summary["payment_adapter"], "local-simulator-only")

    def test_broker_can_only_see_its_own_billing_and_cannot_settle(self) -> None:
        _, north, _ = self.call("GET", "/api/billing/invoices", token="broker-north-demo")
        _, south, _ = self.call("GET", "/api/billing/invoices", token="broker-south-demo")
        self.assertEqual(len(north), 1)
        self.assertEqual(south, [])
        installment = north[0]["installments"][0]
        self.must_fail(403, lambda: self.call(
            "POST", f"/api/installments/{installment['id']}/pay", token="broker-north-demo"
        ))

    def test_reinsurance_allocation_explains_retained_and_ceded_premium(self) -> None:
        _, treaty_rows, _ = self.call("GET", "/api/reinsurance", token="actuary-demo")
        self.assertEqual(len(treaty_rows), 1)
        treaty = treaty_rows[0]
        self.assertEqual(treaty["treaty_type"], "quota_share")
        self.assertEqual(treaty["share"], 0.2)
        self.assertEqual(len(treaty["allocations"]), 1)
        allocation = treaty["allocations"][0]
        self.assertEqual(allocation["policy_number"], "ICP-DEMO-0001")
        premium = self.call("GET", "/api/policies/pol_demo_active")[1]["premium"]
        self.assertAlmostEqual(allocation["ceded_premium"] + allocation["retained_premium"], premium)

    def test_treaty_configuration_validates_types_and_records_audit(self) -> None:
        config = {"id": "demo-surplus-2026", "name": "Synthetic Surplus Layer",
                  "treaty_type": "surplus", "attachment": 100000, "limit_amount": 500000,
                  "share": 0.3}
        status, result, _ = self.call("POST", "/api/reinsurance", config)
        self.assertEqual(status, 201)
        self.assertEqual(result["treaty_type"], "surplus")
        self.assertEqual(result["active"], True)
        self.must_fail(422, lambda: self.call("POST", "/api/reinsurance", {
            **config, "id": "bad-treaty", "treaty_type": "unlimited-risk"
        }))
        self.must_fail(422, lambda: self.call("POST", "/api/reinsurance", {
            **config, "id": "bad-share", "share": 0.99
        }))
        _, events, _ = self.call("GET", "/api/audit")
        self.assertTrue(any(event["action"] == "reinsurance_treaty.created" for event in events))

    def test_invoice_balances_and_due_dates_reconcile_after_simulated_collection(self) -> None:
        _, invoices, _ = self.call("GET", "/api/billing/invoices")
        invoice = invoices[0]
        due_dates = [item["due_date"] for item in invoice["installments"]]
        self.assertEqual(due_dates, sorted(due_dates))
        first_installment = invoice["installments"][0]
        _, payment, _ = self.call(
            "POST", f"/api/installments/{first_installment['id']}/pay", key="reconcile-installment-0001"
        )
        self.assertEqual(payment["payment_status"], "SIMULATED")
        _, refreshed, _ = self.call("GET", f"/api/billing/invoices/{invoice['id']}")
        open_rows = [item for item in refreshed["installments"] if item["state"] == "OPEN"]
        paid_rows = [item for item in refreshed["installments"] if item["state"] == "PAID"]
        self.assertEqual(len(open_rows), 3)
        self.assertEqual(len(paid_rows), 1)
        self.assertAlmostEqual(sum(item["amount"] for item in open_rows), refreshed["outstanding_balance"])
        self.assertAlmostEqual(sum(item["amount"] for item in paid_rows), payment["amount"])

    def test_a_second_new_key_cannot_create_a_duplicate_installment_payment(self) -> None:
        _, invoice_rows, _ = self.call("GET", "/api/billing/invoices")
        installment_id = invoice_rows[0]["installments"][0]["id"]
        self.call("POST", f"/api/installments/{installment_id}/pay", key="settle-once-payment-01")
        self.must_fail(409, lambda: self.call(
            "POST", f"/api/installments/{installment_id}/pay", key="settle-second-key-0002"
        ))
        with self.database.read() as connection:
            count = connection.execute(
                "SELECT COUNT(*) FROM payment_simulations WHERE installment_id=?", (installment_id,)
            ).fetchone()[0]
        self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
