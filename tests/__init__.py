"""Reusable synthetic fixtures and assertions for the insurance integration suite."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, timedelta
from pathlib import Path
from typing import Any

DEMO_ROLE_TOKENS = (
    "operator-demo",
    "underwriter-demo",
    "broker-north-demo",
    "broker-south-demo",
    "adjuster-demo",
    "actuary-demo",
    "support-demo",
)
PROFILE_CATALOG_EXPECTATION = {
    "profiles": 969,
    "factors_per_profile": 101,
    "families": 9,
    "rule_version": "synthetic-profile-bundle-2026.1",
}
SYNTHETIC_CUSTOMERS = (
    {"name": "Taylor Synthetic", "email": "taylor@example.test", "tax_id": "SYNTH-0198"},
    {"name": "Morgan Demo", "email": "morgan@example.test", "tax_id": "SYNTH-0201"},
)


def future_policy_dates(start_offset: int = 10, term_days: int = 364) -> tuple[str, str]:
    """Create stable-shape dates relative to execution without hard-coded calendars."""
    if isinstance(start_offset, bool) or not isinstance(start_offset, int):
        raise TypeError("Start offset must be an integer.")
    if isinstance(term_days, bool) or not isinstance(term_days, int) or term_days < 1:
        raise ValueError("Policy term must contain at least one day.")
    start = date.today() + timedelta(days=start_offset)
    end = start + timedelta(days=term_days)
    return start.isoformat(), end.isoformat()


def synthetic_profile_payload(**overrides: int | float) -> dict[str, int | float]:
    """Return numeric profile observations with optional test-specific variations."""
    base: dict[str, int | float] = {
        "risk_score": 24,
        "insured_value": 180000,
        "deductible": 1200,
        "property_age": 18,
        "roof_age": 8,
    }
    if any(not isinstance(name, str) for name in overrides):
        raise TypeError("Profile override keys must be text.")
    for name, value in overrides.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"Synthetic field {name!r} must be numeric.")
        base[name] = value
    return base


def synthetic_document_payload(claim_id: str, name: str = "evidence.txt") -> dict[str, Any]:
    """Construct metadata-only content for document boundary tests."""
    body = "Synthetic evidence for automated integration tests."
    return {
        "claim_id": claim_id,
        "name": name,
        "media_type": "text/plain",
        "byte_size": len(body.encode("utf-8")),
        "content": body,
    }


def synthetic_proposal_values(product_id: str = "home-basic") -> dict[str, Any]:
    """Provide non-personal numeric proposal values for service-level test setup."""
    start, end = future_policy_dates()
    return {
        "product_id": product_id,
        "insured_value": 180000,
        "deductible": 1200,
        "risk_score": 24,
        "start_date": start,
        "end_date": end,
    }


def assert_mapping_has(test_case: Any, value: Any, required: set[str]) -> None:
    """Assert a returned JSON-like object contains all mandatory response fields."""
    test_case.assertIsInstance(value, Mapping)
    missing = required - set(value)
    test_case.assertEqual(missing, set(), f"Missing response fields: {sorted(missing)}")


def assert_synthetic_result(test_case: Any, result: Mapping[str, Any]) -> None:
    """Assert the shared no-production marker is present in a profile response."""
    assert_mapping_has(test_case, result, {"rule_version", "notice"})
    test_case.assertEqual(result["rule_version"], PROFILE_CATALOG_EXPECTATION["rule_version"])
    test_case.assertIn("synthetic", str(result["notice"]).lower())


def python_source_inventory(root: Path) -> list[str]:
    """Return project-local first-party Python paths in deterministic relative order."""
    candidates = []
    for source_root in ("insurance_core", "tests", "tools"):
        candidates.extend((root / source_root).rglob("*.py"))
    return sorted(path.relative_to(root).as_posix() for path in candidates if path.is_file())


def role_token(role: str) -> str:
    """Resolve one known local test token without accepting arbitrary bearer values."""
    token_by_role = {
        "operator": "operator-demo",
        "underwriter": "underwriter-demo",
        "broker": "broker-north-demo",
        "adjuster": "adjuster-demo",
        "actuary": "actuary-demo",
        "support": "support-demo",
    }
    if role not in token_by_role:
        raise ValueError(f"Unknown test role {role!r}.")
    return token_by_role[role]


def assert_factor_rows(test_case: Any, rows: Any, expected_count: int) -> None:
    """Validate the stable row shape consumed by quote and profile assertions."""
    test_case.assertIsInstance(rows, list)
    test_case.assertEqual(len(rows), expected_count)
    for item in rows:
        assert_mapping_has(test_case, item, {"code", "field", "rule_version", "outcome"})


def assertion_context(label: str, entity_id: str) -> str:
    """Return a bounded, synthetic-only context for assertion messages."""
    safe_label = str(label).replace("\n", " ")[:80]
    safe_identifier = str(entity_id).replace("\n", " ")[:80]
    return f"{safe_label} [{safe_identifier}]"


__all__ = [
    "DEMO_ROLE_TOKENS",
    "PROFILE_CATALOG_EXPECTATION",
    "SYNTHETIC_CUSTOMERS",
    "assert_factor_rows",
    "assert_mapping_has",
    "assert_synthetic_result",
    "assertion_context",
    "future_policy_dates",
    "python_source_inventory",
    "role_token",
    "synthetic_document_payload",
    "synthetic_profile_payload",
    "synthetic_proposal_values",
]
