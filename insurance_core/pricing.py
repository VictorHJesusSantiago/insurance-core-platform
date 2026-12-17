"""Deterministic, explainable demonstration premium calculations."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

from .models import DomainError, PremiumFactor

PRICING_RULE_VERSION = "demo-rating-2026.1"
BASELINE_CLAIM_FREQUENCY = 0.065
BASELINE_SEVERITY = 920.0
EXPENSE_LOAD = 0.19
RISK_MARGIN = 0.08


def calculate_premium(
    product: dict[str, Any],
    proposal: dict[str, Any],
    coverages: list[dict[str, Any]],
) -> dict[str, Any]:
    """Price a synthetic risk with named factors so a human can inspect each input."""
    insured_value = float(proposal["insured_value"])
    deductible = float(proposal["deductible"])
    risk_score = float(proposal["risk_score"])
    if insured_value <= 0 or deductible < 0 or risk_score < 0 or risk_score > 100:
        raise DomainError("The risk inputs fall outside the supported rating range.", 422, "invalid_risk")

    base = insured_value * float(product["base_rate"])
    factors: list[PremiumFactor] = [
        PremiumFactor("base_rate", "Product base rate", product["base_rate"], 1.0, base),
    ]
    coverage_factor = 1.0
    selected_coverages = []
    for coverage in sorted(coverages, key=lambda item: item["id"]):
        selected_limit = float(coverage.get("selected_limit", coverage["limit_amount"]))
        maximum = float(coverage["limit_amount"])
        if selected_limit <= 0 or selected_limit > maximum:
            raise DomainError(
                f"Coverage '{coverage['name']}' limit must be positive and at most {maximum:g}.",
                422,
                "invalid_coverage_limit",
            )
        limit_ratio = selected_limit / maximum
        term = float(coverage["rate_factor"]) * (0.55 + 0.45 * limit_ratio)
        coverage_factor += term
        selected_coverages.append({
            "coverage_id": coverage["id"],
            "name": coverage["name"],
            "selected_limit": round(selected_limit, 2),
            "factor": round(term, 5),
        })
    factors.append(PremiumFactor(
        "selected_coverages", "Selected coverage breadth", selected_coverages,
        coverage_factor, base * (coverage_factor - 1.0),
    ))

    deductible_floor = max(float(product["deductible_min"]), 1.0)
    deductible_credit = min(0.28, max(-0.15, (deductible - deductible_floor) / (deductible_floor * 8)))
    deductible_multiplier = 1.0 - deductible_credit
    factors.append(PremiumFactor(
        "deductible", "Deductible selection", deductible, deductible_multiplier,
        base * coverage_factor * (deductible_multiplier - 1.0),
    ))

    risk_multiplier = 0.72 + (risk_score / 100.0) * 0.9
    factors.append(PremiumFactor(
        "risk_score", "Demonstration risk score", risk_score, risk_multiplier,
        base * coverage_factor * deductible_multiplier * (risk_multiplier - 1.0),
    ))

    days = _period_days(str(proposal["start_date"]), str(proposal["end_date"]))
    term_factor = days / 365.0
    technical = base * coverage_factor * deductible_multiplier * risk_multiplier * term_factor
    factors.append(PremiumFactor(
        "policy_term", "Coverage period", days, term_factor, technical - base * coverage_factor * deductible_multiplier * risk_multiplier,
    ))

    loaded = technical * (1.0 + EXPENSE_LOAD + RISK_MARGIN)
    factors.append(PremiumFactor(
        "expense_load", "Illustrative expense and risk load", EXPENSE_LOAD + RISK_MARGIN,
        1.0 + EXPENSE_LOAD + RISK_MARGIN, loaded - technical,
    ))
    premium = round(max(25.0, loaded), 2)
    return {
        "premium": premium,
        "currency": product["currency"],
        "rule_version": str(product.get("rule_version") or PRICING_RULE_VERSION),
        "factors": [
            {
                "key": factor.key,
                "label": factor.label,
                "input": factor.input_value,
                "multiplier": round(factor.multiplier, 5),
                "contribution": round(factor.contribution, 2),
            }
            for factor in factors
        ],
        "technical_premium": round(technical, 2),
        "illustrative_loads": {"expenses": EXPENSE_LOAD, "risk_margin": RISK_MARGIN},
    }


def _period_days(start: str, end: str) -> int:
    try:
        day_count = (date.fromisoformat(end) - date.fromisoformat(start)).days
    except ValueError as exc:
        raise DomainError("Coverage dates must be valid ISO calendar dates.", 422, "invalid_dates") from exc
    if day_count < 1 or day_count > 740:
        raise DomainError("Coverage period is outside the supported range.", 422, "invalid_dates")
    return day_count


def factors_json(result: dict[str, Any]) -> str:
    return json.dumps(result["factors"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def explain_premium(result: dict[str, Any]) -> dict[str, Any]:
    """Summarize the calculation for a quote screen and identify non-advisory context."""
    factors = result.get("factors", [])
    if not isinstance(factors, list) or not factors:
        raise DomainError("Premium result has no explainable factor list.", 500, "invalid_rating_result")
    total_contribution = round(sum(float(item.get("contribution", 0)) for item in factors), 2)
    return {
        "currency": result.get("currency", "USD"),
        "premium": round(float(result["premium"]), 2),
        "technical_premium": round(float(result.get("technical_premium", 0)), 2),
        "rule_version": result.get("rule_version", PRICING_RULE_VERSION),
        "factor_count": len(factors),
        "contribution_total": total_contribution,
        "factors": factors,
        "notice": "Synthetic demonstration math; not an actuarial recommendation.",
    }
