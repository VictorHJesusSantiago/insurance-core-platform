"""Versioned demonstration underwriting rules with human referral explanations."""

from __future__ import annotations

from typing import Any

from .underwriting_profiles import (
    PROFILE_RULE_VERSION,
    evaluate_product_profile,
    profile_families,
    profile_metadata,
)
from .underwriting_profiles.engine import profile_fields, validate_factor_output

UNDERWRITING_RULE_VERSION = "demo-underwriting-2026.1"

RULE_CATALOG = [
    {"code": "risk_score_standard", "field": "risk_score", "range": "0 to less than 68",
     "outcome": "APPROVED unless another factor refers", "requires_human": False},
    {"code": "risk_score_refer", "field": "risk_score", "range": "68 to less than 85",
     "outcome": "REFERRED", "requires_human": True},
    {"code": "risk_score_decline", "field": "risk_score", "range": "85 to 100",
     "outcome": "DECLINED", "requires_human": False},
    {"code": "insured_value_fast_track", "field": "insured_value",
     "range": "at most 500000 property or 250000 other demo lines",
     "outcome": "Higher values are REFERRED", "requires_human": True},
    {"code": "minimum_deductible", "field": "deductible",
     "range": "must meet product minimum", "outcome": "DECLINED when below minimum",
     "requires_human": False},
]


def rule_catalog() -> dict[str, Any]:
    """Return the active illustrative checks that explain quote routing behavior."""
    return {
        "version": UNDERWRITING_RULE_VERSION,
        "profile_rule_version": PROFILE_RULE_VERSION,
        "profile_catalog": profile_metadata(),
        "profile_families": profile_families(),
        "profile_fields": profile_fields(),
        "manual_review_policy": "REFERRED quotes can only be approved or declined by an underwriter.",
        "rules": [dict(item) for item in RULE_CATALOG],
        "notice": "Demonstration criteria are not a production underwriting guide.",
    }


def evaluate_risk(proposal: dict[str, Any], product: dict[str, Any]) -> dict[str, Any]:
    """Return a decision plus ordered evidence; risky cases are referred to a person."""
    score = float(proposal["risk_score"])
    value = float(proposal["insured_value"])
    deductible = float(proposal["deductible"])
    factors: list[dict[str, Any]] = []
    hard_decline = False
    refer = False

    if score >= 85:
        hard_decline = True
        factors.append(_factor("risk_score", "Synthetic risk score is outside this demo product's appetite.", "decline", score))
    elif score >= 68:
        refer = True
        factors.append(_factor("risk_score", "Elevated synthetic risk score requires a human review.", "refer", score))
    else:
        factors.append(_factor("risk_score", "Synthetic risk score is within the standard band.", "pass", score))

    max_value = 500_000.0 if product["line"] == "property" else 250_000.0
    if value > max_value:
        refer = True
        factors.append(_factor("insured_value", f"Insured value exceeds the demo fast-track limit of {max_value:.0f}.", "refer", value))
    else:
        factors.append(_factor("insured_value", "Insured value is within the demo fast-track limit.", "pass", value))

    floor = float(product["deductible_min"])
    if deductible < floor:
        hard_decline = True
        factors.append(_factor("deductible", f"Deductible is below the product minimum of {floor:.0f}.", "decline", deductible))
    else:
        factors.append(_factor("deductible", "Deductible meets the product minimum.", "pass", deductible))

    profile_input = {
        field: proposal[field]
        for field in ("risk_score", "insured_value", "deductible")
        if field in proposal
    }
    profile_result = evaluate_product_profile(str(product["id"]), profile_input)
    profile_summary = summarize_profile_result(profile_result)
    factors.append({
        "code": "underwriting_profile_bundle",
        "explanation": "A stable product profile evaluates 101 synthetic risk dimensions.",
        "outcome": "refer" if profile_summary["manual_review_required"] else "pass",
        "observed_value": profile_summary["rating_multiplier"],
        "profile_id": profile_summary["profile_id"],
        "rule_version": profile_summary["rule_version"],
        "factor_count": profile_summary["factor_count"],
        "review_factor_codes": profile_summary["review_factor_codes"],
    })
    if profile_summary["manual_review_required"]:
        refer = True

    decision = "DECLINED" if hard_decline else "REFERRED" if refer else "APPROVED"
    reason = {
        "APPROVED": "All configured demonstration checks passed.",
        "REFERRED": "One or more configured factors require a human underwriting decision.",
        "DECLINED": "A configured demonstration eligibility rule failed.",
    }[decision]
    return {
        "decision": decision,
        "rule_version": UNDERWRITING_RULE_VERSION,
        "profile_id": profile_summary["profile_id"],
        "profile_rule_version": profile_summary["rule_version"],
        "profile_evaluation": profile_result,
        "reason": reason,
        "factors": factors,
        "manual_review_required": decision == "REFERRED",
    }


def _factor(code: str, explanation: str, outcome: str, value: Any) -> dict[str, Any]:
    return {"code": code, "explanation": explanation, "outcome": outcome, "observed_value": value}


def summarize_profile_result(result: dict[str, Any]) -> dict[str, Any]:
    """Reduce a factor calculation to a safe operator summary while keeping its evidence count."""
    factor_rows = result.get("factors", [])
    valid = [item for item in factor_rows if isinstance(item, dict) and validate_factor_output(item)]
    referred = [item["code"] for item in valid if item["outcome"] == "REFER"]
    return {
        "profile_id": result.get("profile_id"),
        "rule_version": result.get("rule_version", PROFILE_RULE_VERSION),
        "factor_count": len(valid),
        "rating_multiplier": result.get("rating_multiplier"),
        "decision_signal": "REFERRED" if referred else "STANDARD",
        "manual_review_required": bool(referred),
        "review_factor_codes": referred,
    }


def profile_explanation(result: dict[str, Any], maximum_factors: int = 25) -> dict[str, Any]:
    """Provide a bounded explanation for user interfaces that cannot render 101 rows at once."""
    if isinstance(maximum_factors, bool) or not isinstance(maximum_factors, int):
        raise ValueError("Factor page size must be an integer.")
    if not 1 <= maximum_factors <= 101:
        raise ValueError("Factor page size must be from 1 to 101.")
    factor_rows = result.get("factors", [])
    valid = [item for item in factor_rows if isinstance(item, dict) and validate_factor_output(item)]
    return {
        **summarize_profile_result(result),
        "factors": valid[:maximum_factors],
        "factors_omitted": max(0, len(valid) - maximum_factors),
        "notice": "Profile results are synthetic examples and not actuarial advice.",
    }


def profile_factor_fields() -> tuple[str, ...]:
    """Return the immutable schema used when profile factors are created."""
    return tuple(profile_fields())


def validate_profile_selection(profile_id: str, value: Any) -> bool:
    """Check a selected profile against the catalog before asking a human to review it."""
    if not isinstance(profile_id, str) or not isinstance(value, dict):
        return False
    return profile_id.startswith("UP-") and all(
        key in profile_factor_fields() and isinstance(item, (int, float)) and not isinstance(item, bool)
        for key, item in value.items()
    )


def profile_review_summary(result: dict[str, Any]) -> str:
    """Render a short deterministic note while leaving decisions to existing role controls."""
    summary = summarize_profile_result(result)
    if summary["manual_review_required"]:
        count = len(summary["review_factor_codes"])
        return f"{count} synthetic profile factors indicate human review."
    return "No synthetic profile factor crossed the local review threshold."
