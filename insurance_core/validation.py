"""Validation and privacy helpers shared by API and service modules."""

from __future__ import annotations

import json
import math
import re
from datetime import date
from typing import Any

from .models import DomainError

EMAIL_RE = re.compile(r"^[^\s@]{1,80}@[^\s@]{1,120}\.[A-Za-z]{2,24}$")
IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,63}$")
PHONE_RE = re.compile(r"^[+0-9 ()-]{7,24}$")
PII_KEYS = {
    "email", "phone", "tax_id", "national_id", "address", "birth_date", "rationale", "reason",
    "closure_note", "description", "notes", "subject", "name", "display_name", "explanation",
}
MAX_JSON_BYTES = 64 * 1024


def object_payload(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise DomainError("Request body must be a JSON object.", 400, "invalid_body")
    return value


def required_text(payload: dict[str, Any], key: str, label: str, limit: int = 160) -> str:
    value = payload.get(key)
    if not isinstance(value, str):
        raise DomainError(f"{label} is required.", 422, "validation_error")
    normalized = " ".join(value.split())
    if not normalized or len(normalized) > limit:
        raise DomainError(f"{label} must contain 1 to {limit} characters.", 422, "validation_error")
    if any(ord(char) < 32 for char in normalized):
        raise DomainError(f"{label} contains unsupported control characters.", 422, "validation_error")
    return normalized


def optional_text(payload: dict[str, Any], key: str, label: str, limit: int = 500) -> str:
    value = payload.get(key, "")
    if value is None:
        return ""
    if not isinstance(value, str) or len(value) > limit:
        raise DomainError(f"{label} must be text of at most {limit} characters.", 422, "validation_error")
    return " ".join(value.split())


def bounded_number(
    payload: dict[str, Any], key: str, label: str, low: float, high: float, default: float | None = None
) -> float:
    value = payload.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DomainError(f"{label} must be a number.", 422, "validation_error")
    number = float(value)
    if not math.isfinite(number) or number < low or number > high:
        raise DomainError(f"{label} must be between {low:g} and {high:g}.", 422, "validation_error")
    return number


def integer_value(payload: dict[str, Any], key: str, label: str, low: int, high: int, default: int) -> int:
    value = payload.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int) or value < low or value > high:
        raise DomainError(f"{label} must be a whole number from {low} to {high}.", 422, "validation_error")
    return value


def identifier(value: Any, label: str) -> str:
    if not isinstance(value, str) or not IDENTIFIER_RE.fullmatch(value):
        raise DomainError(f"{label} has an invalid format.", 422, "validation_error")
    return value


def email_address(value: Any) -> str:
    if not isinstance(value, str) or not EMAIL_RE.fullmatch(value.strip()):
        raise DomainError("A valid email address is required.", 422, "validation_error")
    return value.strip().lower()


def phone_number(value: Any) -> str:
    if not isinstance(value, str) or not PHONE_RE.fullmatch(value.strip()):
        raise DomainError("A valid phone number is required.", 422, "validation_error")
    return value.strip()


def policy_period(start_value: Any, end_value: Any) -> tuple[str, str]:
    try:
        start = date.fromisoformat(str(start_value))
        end = date.fromisoformat(str(end_value))
    except ValueError as exc:
        raise DomainError("Coverage dates must use YYYY-MM-DD.", 422, "validation_error") from exc
    if end <= start or (end - start).days > 740:
        raise DomainError("End date must follow start date and span at most 740 days.", 422, "validation_error")
    return start.isoformat(), end.isoformat()


def dump_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def mask_pii(value: Any, parent_key: str = "") -> Any:
    """Mask common personal fields recursively before audit/event logging."""
    if isinstance(value, dict):
        safe: dict[str, Any] = {}
        for key, item in value.items():
            if key.lower() in PII_KEYS:
                safe[key] = "[REDACTED]"
            else:
                safe[key] = mask_pii(item, key)
        return safe
    if isinstance(value, list):
        return [mask_pii(item, parent_key) for item in value]
    return value


def safe_excerpt(value: str, limit: int = 180) -> str:
    normalized = " ".join(value.split())
    return normalized[:limit] + ("…" if len(normalized) > limit else "")


def boolean_value(payload: dict[str, Any], key: str, label: str, default: bool = False) -> bool:
    value = payload.get(key, default)
    if not isinstance(value, bool):
        raise DomainError(f"{label} must be true or false.", 422, "validation_error")
    return value


def choice_value(payload: dict[str, Any], key: str, label: str, allowed: set[str], default: str | None = None) -> str:
    value = payload.get(key, default)
    if not isinstance(value, str) or value not in allowed:
        choices = ", ".join(sorted(allowed))
        raise DomainError(f"{label} must be one of: {choices}.", 422, "validation_error")
    return value


def label_code(payload: dict[str, Any], key: str, label: str, limit: int = 48) -> str:
    value = required_text(payload, key, label, limit).lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", value):
        raise DomainError(f"{label} may contain lowercase letters, digits, dots, underscores, and hyphens.",
                          422, "validation_error")
    return value
