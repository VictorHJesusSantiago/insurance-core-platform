"""Explainable evaluator shared by the local synthetic underwriting profile catalog."""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable
from typing import Any

PROFILE_RULE_VERSION = "synthetic-profile-bundle-2026.1"
MIN_FACTOR_MULTIPLIER = 0.65
MAX_FACTOR_MULTIPLIER = 1.55
MIN_BUNDLE_MULTIPLIER = 0.75
MAX_BUNDLE_MULTIPLIER = 1.35
MANUAL_REVIEW_DEVIATION = 0.42

RISK_FIELDS = (
    "risk_score",
    "insured_value",
    "deductible",
    "property_age",
    "roof_age",
    "electrical_age",
    "plumbing_age",
    "heating_age",
    "square_meters",
    "storeys",
    "distance_fire_station_km",
    "distance_hydrant_m",
    "distance_floodplain_km",
    "flood_depth_cm",
    "earthquake_zone",
    "wildfire_distance_km",
    "storm_exposure",
    "hail_frequency",
    "wind_speed_p95",
    "lightning_density",
    "drainage_capacity",
    "foundation_rating",
    "roof_material_score",
    "wall_material_score",
    "basement_flag",
    "fire_alarm_quality",
    "sprinkler_coverage_pct",
    "smoke_detector_count",
    "burglar_alarm_score",
    "deadbolt_count",
    "security_patrol_hours",
    "claims_history_5y",
    "water_losses_5y",
    "fire_losses_5y",
    "theft_losses_5y",
    "occupancy_hours_weekly",
    "vacancy_days_yearly",
    "commercial_activity_index",
    "hazardous_material_kg",
    "cooking_equipment_count",
    "combustible_storage_m2",
    "maintenance_delay_days",
    "inspection_age_days",
    "contractor_quality_score",
    "plumbing_leak_sensors",
    "remote_monitoring_score",
    "building_code_year",
    "renovation_year",
    "first_response_minutes",
    "exposed_glass_m2",
    "pool_safety_score",
    "tree_canopy_pct",
    "roof_condition_score",
    "electrical_panel_score",
    "heating_maintenance_days",
    "chimney_cleaning_days",
    "roof_drain_count",
    "flood_barrier_height_cm",
    "backup_power_hours",
    "generator_fuel_liters",
    "fire_extinguisher_count",
    "elevator_count",
    "occupancy_density",
    "emergency_exit_count",
    "fire_door_count",
    "material_flammability_score",
    "basement_sump_capacity",
    "sewage_backflow_protection",
    "historical_preservation_flag",
    "coastal_distance_km",
    "subsidence_rate_mm_year",
    "snow_load_index",
    "ice_dam_history",
    "earthquake_retrofit_score",
    "seismic_magnitude_p95",
    "lightning_rod_score",
    "vegetation_clearance_m",
    "wildfire_weather_days",
    "water_supply_redundancy",
    "water_pressure_kpa",
    "fire_department_coverage",
    "central_station_distance_km",
    "sprinkler_test_age_days",
    "alarm_test_age_days",
    "theft_deterrence_score",
    "public_access_hours",
    "point_of_sale_protection",
    "refrigeration_alarm_score",
    "supply_chain_concentration",
    "seasonal_revenue_share",
    "customer_density",
    "cyber_controls_score",
    "data_records_count",
    "network_uptime_pct",
    "access_review_age_days",
    "backup_restore_test_age",
    "encryption_coverage_pct",
    "employee_turnover_rate",
    "fraud_loss_ratio",
    "complaint_rate",
    "claim_frequency_proxy",
    "repair_cost_index",
    "labor_cost_index",
    "parts_availability_days",
    "salvage_value_pct",
    "recovery_rate_pct",
    "deductible_relief_pct",
)


def _bounded(value: float, lower: float, upper: float) -> float:
    """Clamp a finite demonstration factor to its documented safe range."""
    return min(upper, max(lower, value))


def _numeric(payload: dict[str, Any], field: str, default: float) -> float:
    """Read a numeric risk observation without accepting booleans or infinities."""
    value = payload.get(field, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"Risk field {field!r} must be numeric.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"Risk field {field!r} must be finite.")
    return numeric


def evaluate_factor(
    profile_id: str,
    code: str,
    field: str,
    payload: dict[str, Any],
    pivot: float,
    weight: float,
    direction: int,
    scale: float,
) -> dict[str, Any]:
    """Explain one bounded factor with actual input, comparison point, and contribution."""
    if field not in RISK_FIELDS:
        raise ValueError(f"Unknown risk field {field!r}.")
    if not code or len(code) > 64:
        raise ValueError("Factor code must be a nonempty value under 64 characters.")
    if direction not in {-1, 1}:
        raise ValueError("Factor direction must be -1 or 1.")
    if scale <= 0 or weight < 0:
        raise ValueError("Factor scale must be positive and weight cannot be negative.")
    observed = _numeric(payload, field, pivot)
    normalized_delta = (observed - pivot) / scale
    signed_delta = normalized_delta * direction
    multiplier = _bounded(1.0 + signed_delta * weight, MIN_FACTOR_MULTIPLIER, MAX_FACTOR_MULTIPLIER)
    review = abs(signed_delta) >= MANUAL_REVIEW_DEVIATION
    outcome = "REFER" if review else "PASS"
    return {
        "profile_id": profile_id,
        "code": code,
        "field": field,
        "observed_value": observed,
        "pivot": pivot,
        "normalized_deviation": round(signed_delta, 6),
        "weight": weight,
        "multiplier": round(multiplier, 6),
        "outcome": outcome,
        "rule_version": PROFILE_RULE_VERSION,
    }


def _aggregate(factors: list[dict[str, Any]]) -> float:
    """Use the geometric mean to keep a large factor bundle numerically stable."""
    if not factors:
        raise ValueError("A profile must include at least one rating factor.")
    log_sum = sum(math.log(float(item["multiplier"])) for item in factors)
    geometric_mean = math.exp(log_sum / len(factors))
    return round(_bounded(geometric_mean, MIN_BUNDLE_MULTIPLIER, MAX_BUNDLE_MULTIPLIER), 6)


def evaluate_factor_bundle(
    profile_id: str,
    handlers: Iterable[Callable[[dict[str, Any]], dict[str, Any]]],
    payload: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate every configured rule in stable order and retain a full explanation."""
    if not isinstance(payload, dict):
        raise ValueError("Profile input must be a JSON object.")
    if not is_valid_profile_payload(payload):
        raise ValueError("Profile input contains an unknown field or a nonfinite numeric value.")
    factor_list = [handler(payload) for handler in handlers]
    if any(item["profile_id"] != profile_id for item in factor_list):
        raise ValueError("Profile factor returned an inconsistent profile identifier.")
    multiplier = _aggregate(factor_list)
    referred = any(item["outcome"] == "REFER" for item in factor_list)
    return {
        "profile_id": profile_id,
        "rule_version": PROFILE_RULE_VERSION,
        "factor_count": len(factor_list),
        "rating_multiplier": multiplier,
        "decision_signal": "REFERRED" if referred else "STANDARD",
        "manual_review_required": referred,
        "factors": factor_list,
        "notice": "Synthetic factors are demonstration data, not actuarial guidance.",
    }


def validate_factor_output(result: dict[str, Any]) -> bool:
    """Validate the public factor contract before an API response is serialized."""
    required = {"profile_id", "code", "field", "multiplier", "outcome", "rule_version"}
    if not required.issubset(result):
        return False
    if result["field"] not in RISK_FIELDS:
        return False
    if not MIN_FACTOR_MULTIPLIER <= float(result["multiplier"]) <= MAX_FACTOR_MULTIPLIER:
        return False
    return result["outcome"] in {"PASS", "REFER"}


def profile_fields() -> list[str]:
    """Return a copy of the accepted factor input fields for the operator console."""
    return list(RISK_FIELDS)


def profile_rules_version() -> str:
    """Expose the immutable version label recorded with each synthetic result."""
    return PROFILE_RULE_VERSION


def is_valid_profile_payload(payload: Any) -> bool:
    """Offer a side-effect-free structural check for callers before evaluation."""
    if not isinstance(payload, dict):
        return False
    return all(key in RISK_FIELDS and isinstance(value, (int, float)) and not isinstance(value, bool)
               and math.isfinite(float(value)) for key, value in payload.items())
