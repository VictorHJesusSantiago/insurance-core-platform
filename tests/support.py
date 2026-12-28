"""Reusable isolated app fixture for service and API integration tests."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from insurance_core.access import authenticate
from insurance_core.api import OperationsApplication
from insurance_core.models import DomainError
from insurance_core.seed import seed_demo
from insurance_core.store import Database
from tests import synthetic_document_payload, synthetic_profile_payload


class ApplicationCase:
    """Build an isolated database and provide API calls with realistic auth boundaries."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="insurance-core-test-")
        self.root = Path(self.temp.name)
        self.database = Database(self.root / "test.sqlite")
        self.static = self.root / "web"
        self.static.mkdir()
        self.app = OperationsApplication(self.database, self.static)
        self.seed_counts = seed_demo(self.database)
        self.sequence = 0

    def tearDown(self) -> None:
        self.temp.cleanup()

    def principal(self, token: str = "operator-demo"):
        return authenticate(f"Bearer {token}")

    def call(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
        token: str = "operator-demo",
        key: str | None = None,
    ) -> tuple[int, Any, bool]:
        """Invoke a command through the same route and idempotency layer as HTTP."""
        body = payload or {}
        principal = self.principal(token)
        if method == "GET":
            status, response = self.app.handle(method, path, principal, body)
            return status, response, False
        self.sequence += 1
        chosen_key = key or f"test-key-{self.sequence:06d}"
        return self.app.mutate(
            principal,
            path,
            chosen_key,
            body,
            lambda connection: self.app.handle(method, path, principal, body, connection),
        )

    def must_fail(self, status: int, operation: Any) -> DomainError:
        try:
            operation()
        except DomainError as error:
            if status != error.status:
                raise AssertionError(f"Expected HTTP {status}, received HTTP {error.status}") from error
            return error
        raise AssertionError(f"Expected a DomainError with HTTP status {status}")

    def future_dates(self, offset: int = 10) -> tuple[str, str]:
        from datetime import date, timedelta
        start = date.today() + timedelta(days=offset)
        end = start + timedelta(days=364)
        return start.isoformat(), end.isoformat()

    def proposal_payload(self, risk_score: float = 24, broker_id: str | None = "broker-north") -> dict[str, Any]:
        start, end = self.future_dates()
        return {
            "product_id": "home-basic",
            "broker_id": broker_id,
            "customer_name": "Taylor Synthetic",
            "email": "taylor@example.test",
            "phone": "+1 555 010 0198",
            "tax_id": "SYNTH-TEST-0198",
            "insured_value": 210000,
            "deductible": 1500,
            "risk_score": risk_score,
            "start_date": start,
            "end_date": end,
        }

    def profile_payload(self, **overrides: int | float) -> dict[str, int | float]:
        """Return a shared synthetic profile payload, rejecting nonnumeric test overrides."""
        return synthetic_profile_payload(**overrides)

    def document_payload(self, claim_id: str, name: str = "evidence.txt") -> dict[str, Any]:
        """Use one consistent UTF-8 sample whose declared size matches encoded bytes."""
        return synthetic_document_payload(claim_id, name)

    def role_token(self, role: str) -> str:
        """Map a test role name to a fixed local bearer token."""
        from tests import role_token

        return role_token(role)

    def quote_payload_for_risk(self, risk_score: float) -> dict[str, Any]:
        """Create a full synthetic proposal with only its routing score varied."""
        payload = self.proposal_payload(risk_score=risk_score)
        payload["coverage_limits"] = {"building": 250000, "contents": 75000}
        return payload

    def assert_success_payload(self, status: int, value: Any) -> None:
        """Fail with a compact state-aware message when a test unexpectedly gets an error."""
        self.assertIn(status, {200, 201}, f"Expected a successful HTTP response; got {status}: {value}")

    def latest_audit_events(self, action: str | None = None) -> list[dict[str, Any]]:
        """Read audit rows through the API so tests retain real authorization behavior."""
        status, events, _ = self.call("GET", "/api/audit")
        self.assertEqual(status, 200)
        if action is None:
            return events
        return [item for item in events if item["action"] == action]

    def invoke_profile(self, profile_id: str, payload: dict[str, Any]) -> tuple[int, Any, bool]:
        """Exercise dynamic rule modules only through the authenticated API boundary."""
        return self.call("POST", f"/api/rules/profiles/{profile_id}/evaluate", payload)

    def assert_profile_snapshot(self, result: dict[str, Any], profile_id: str) -> None:
        """Require a quote or profile report to retain its selected rule bundle."""
        self.assertEqual(result.get("profile_id"), profile_id)
        self.assertEqual(result.get("rule_version"), "synthetic-profile-bundle-2026.1")
        self.assertEqual(result.get("factor_count"), 101)

    def proposal_for_channel(self, broker_id: str) -> dict[str, Any]:
        """Create an owned synthetic proposal payload for broker scoping assertions."""
        payload = self.proposal_payload()
        payload["broker_id"] = broker_id
        return payload
