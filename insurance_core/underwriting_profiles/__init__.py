"""Versioned synthetic rule profiles with lazy loading and explicit explanations."""

from __future__ import annotations

import hashlib
import importlib
import re
from typing import Any

from .engine import PROFILE_RULE_VERSION, RISK_FIELDS

PROFILE_COUNT = 969
PROFILE_PREFIX = "UP"
PROFILE_FAMILIES = (
    "property-basic",
    "property-commercial",
    "property-condominium",
    "property-rural",
    "motor-private",
    "motor-commercial",
    "liability-professional",
    "marine-cargo",
    "small-business",
)
PROFILE_ID_PATTERN = re.compile(r"^UP-(\d{4})$")
MAX_PAGE_SIZE = 100


def _profile_number(profile_id: str) -> int:
    """Parse a public profile identifier and reject values outside the catalog."""
    if not isinstance(profile_id, str):
        raise ValueError("Profile identifier must be text.")
    match = PROFILE_ID_PATTERN.fullmatch(profile_id)
    if match is None:
        raise ValueError("Profile identifier must use the UP-0001 format.")
    number = int(match.group(1))
    if not 1 <= number <= PROFILE_COUNT:
        raise ValueError("Profile identifier is not in the local demonstration catalog.")
    return number


def _family_for(number: int) -> str:
    """Select a stable synthetic product family for catalog descriptions."""
    return PROFILE_FAMILIES[(number - 1) % len(PROFILE_FAMILIES)]


def _profile_module_name(number: int) -> str:
    """Return the implementation module path without importing the entire catalog."""
    return f"{__name__}.profile_{number:04d}"


def _module_for(profile_id: str):
    """Load one profile on demand and leave other independent modules untouched."""
    number = _profile_number(profile_id)
    return importlib.import_module(_profile_module_name(number))


def profile_summary(number: int) -> dict[str, Any]:
    """Describe one profile using stable metadata suitable for API responses."""
    if isinstance(number, bool) or not isinstance(number, int) or not 1 <= number <= PROFILE_COUNT:
        raise ValueError("Profile number is outside the configured catalog.")
    return {
        "profile_id": f"{PROFILE_PREFIX}-{number:04d}",
        "family": _family_for(number),
        "display_name": f"Synthetic {_family_for(number).replace('-', ' ').title()} Profile {number:04d}",
        "rule_version": PROFILE_RULE_VERSION,
        "factor_count": 101,
        "production_rule": False,
    }


def list_profiles(offset: int = 0, limit: int = 50, family: str | None = None) -> dict[str, Any]:
    """Return a bounded page of synthetic profiles without importing their code."""
    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise ValueError("Offset must be a nonnegative integer.")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= MAX_PAGE_SIZE:
        raise ValueError(f"Page size must be from 1 to {MAX_PAGE_SIZE}.")
    if family is not None and family not in PROFILE_FAMILIES:
        raise ValueError("Unknown synthetic profile family.")
    numbers = range(1, PROFILE_COUNT + 1)
    selected = [number for number in numbers if family is None or _family_for(number) == family]
    page = selected[offset:offset + limit]
    return {
        "rule_version": PROFILE_RULE_VERSION,
        "total": len(selected),
        "offset": offset,
        "limit": limit,
        "profiles": [profile_summary(number) for number in page],
        "next_offset": offset + len(page) if offset + len(page) < len(selected) else None,
    }


def get_profile(profile_id: str) -> dict[str, Any]:
    """Load a single profile and return its catalog description and field schema."""
    number = _profile_number(profile_id)
    profile = _module_for(profile_id)
    return {
        **profile_summary(number),
        "fields": list(RISK_FIELDS),
        "implementation": profile.__name__.rsplit(".", 1)[-1],
    }


def evaluate_profile(profile_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one profile, retain 101 factor explanations, and preserve its version."""
    number = _profile_number(profile_id)
    profile = _module_for(profile_id)
    result = profile.evaluate(payload)
    if result["profile_id"] != profile_id:
        raise RuntimeError("Loaded profile returned a mismatched public identifier.")
    return {
        **result,
        "family": _family_for(number),
        "profile_number": number,
        "input_fields_provided": sorted(payload),
    }


def profile_for_product(product_id: str) -> str:
    """Choose a stable synthetic profile for a product identifier."""
    if not isinstance(product_id, str) or not product_id.strip():
        raise ValueError("An active product identifier is required for profile selection.")
    digest = hashlib.sha256(product_id.strip().lower().encode("utf-8")).digest()
    number = int.from_bytes(digest[:4], "big") % PROFILE_COUNT + 1
    return f"{PROFILE_PREFIX}-{number:04d}"


def profile_version(profile_id: str) -> str:
    """Resolve and return the rule version stored with profile decisions."""
    _profile_number(profile_id)
    return PROFILE_RULE_VERSION


def evaluate_product_profile(product_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Bind profile selection to a product and return the complete factor report."""
    profile_id = profile_for_product(product_id)
    result = evaluate_profile(profile_id, payload)
    result["product_id"] = product_id
    result["selection_method"] = "stable-local-product-hash"
    return result


def field_catalog() -> list[dict[str, Any]]:
    """Provide field names and default behavior for input form construction."""
    return [
        {"name": field, "type": "number", "required": False, "default": "profile pivot"}
        for field in RISK_FIELDS
    ]


def profile_count() -> int:
    """Return the number of first-party local rule bundles."""
    return PROFILE_COUNT


def profile_families() -> list[str]:
    """Return the supported demonstration families without exposing file paths."""
    return list(PROFILE_FAMILIES)


def profile_metadata() -> dict[str, Any]:
    """Describe catalog limits and the synthetic status in a stable API shape."""
    return {
        "count": PROFILE_COUNT,
        "family_count": len(PROFILE_FAMILIES),
        "factor_count_per_profile": 101,
        "rule_version": PROFILE_RULE_VERSION,
        "identifier_pattern": "UP-0001 through UP-0969",
        "synthetic_only": True,
    }


def validate_profile_request(profile_id: Any, payload: Any) -> bool:
    """Perform an inexpensive structural validation before dynamic imports."""
    if not isinstance(profile_id, str) or PROFILE_ID_PATTERN.fullmatch(profile_id) is None:
        return False
    try:
        _profile_number(profile_id)
    except ValueError:
        return False
    return isinstance(payload, dict) and all(field in RISK_FIELDS for field in payload)


def list_profile_ids() -> tuple[str, ...]:
    """Return immutable profile identifiers for local CLI or report consumers."""
    return tuple(f"{PROFILE_PREFIX}-{number:04d}" for number in range(1, PROFILE_COUNT + 1))


def evaluate_profile_many(
    profile_ids: list[str], payload: dict[str, Any], maximum: int = 20
) -> list[dict[str, Any]]:
    """Evaluate a bounded comparison set for operator explainability."""
    if not isinstance(profile_ids, list) or not profile_ids:
        raise ValueError("Provide at least one profile identifier.")
    if len(profile_ids) > maximum:
        raise ValueError(f"At most {maximum} profiles can be compared at once.")
    if len(set(profile_ids)) != len(profile_ids):
        raise ValueError("Duplicate profile identifiers are not allowed.")
    return [evaluate_profile(profile_id, payload) for profile_id in profile_ids]


__all__ = [
    "PROFILE_COUNT",
    "PROFILE_FAMILIES",
    "PROFILE_RULE_VERSION",
    "evaluate_product_profile",
    "evaluate_profile",
    "evaluate_profile_many",
    "field_catalog",
    "get_profile",
    "list_profile_ids",
    "list_profiles",
    "profile_count",
    "profile_families",
    "profile_for_product",
    "profile_metadata",
    "profile_summary",
    "profile_version",
    "validate_profile_request",
]
