"""Small deterministic helpers for identifiers, UTC timestamps, and audit records."""

from __future__ import annotations

import hashlib
import json
import secrets
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from .models import Principal
from .validation import mask_pii

AUDIT_MAX_DEPTH = 6
AUDIT_MAX_COLLECTION = 50
AUDIT_MAX_STRING = 500


def now_utc() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def new_id(prefix: str) -> str:
    return f"{prefix}_{secrets.token_hex(6)}"


def stable_hash(value: str) -> str:
    """Produce a content fingerprint for idempotency comparisons and evidence metadata."""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def iso_date_utc() -> str:
    """Return a date string based on the same UTC clock used by event timestamps."""
    return datetime.now(UTC).date().isoformat()


def cents(value: float) -> int:
    """Convert a monetary decimal to integer cents with normal half-up rounding."""
    rounded = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return int(rounded * 100)


def record_audit(
    connection: Any,
    principal: Principal,
    action: str,
    entity_type: str,
    entity_id: str,
    details: Any,
) -> None:
    safe_json = safe_json_dump(sanitize_audit_context(details))
    connection.execute(
        "INSERT INTO audit_events(actor, role, action, entity_type, entity_id, details_json, created_at) "
        "VALUES(?, ?, ?, ?, ?, ?, ?)",
        (principal.subject, principal.role, action, entity_type, entity_id, safe_json, now_utc()),
    )


def load_json(value: str, fallback: Any = None) -> Any:
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return fallback


def sanitize_audit_context(value: Any, depth: int = 0) -> Any:
    """Redact personal fields, bound nested event size, and retain useful decision context."""
    if depth > AUDIT_MAX_DEPTH:
        return "[DEPTH_LIMIT]"
    masked = mask_pii(value)
    if isinstance(masked, Mapping):
        items = sorted(masked.items(), key=lambda item: str(item[0]))[:AUDIT_MAX_COLLECTION]
        return {
            normalize_audit_key(key): sanitize_audit_context(item, depth + 1)
            for key, item in items
        }
    if isinstance(masked, Sequence) and not isinstance(masked, (str, bytes, bytearray)):
        return [sanitize_audit_context(item, depth + 1) for item in masked[:AUDIT_MAX_COLLECTION]]
    if isinstance(masked, str):
        return bounded_text(masked, AUDIT_MAX_STRING)
    if isinstance(masked, (int, float, bool)) or masked is None:
        return masked
    return bounded_text(str(masked), AUDIT_MAX_STRING)


def normalize_audit_key(value: Any) -> str:
    """Normalize arbitrary event keys so malformed objects cannot become huge labels."""
    result = "".join(character for character in str(value).strip() if character.isalnum() or character in "._-")
    return bounded_text(result, 80) or "unknown"


def bounded_text(value: str, maximum: int = AUDIT_MAX_STRING) -> str:
    """Collapse control characters and truncate event prose at a stable boundary."""
    if not isinstance(value, str):
        value = str(value)
    safe = " ".join(value.replace("\x00", " ").split())
    if len(safe) <= maximum:
        return safe
    return safe[:maximum - 1] + "…"


def safe_json_dump(value: Any) -> str:
    """Serialize a value deterministically without accepting NaN or Infinity tokens."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def safe_json_load(value: Any, fallback: Any = None) -> Any:
    """Load JSON only from text and return a caller-owned fallback on malformed content."""
    if not isinstance(value, str):
        return fallback
    try:
        return json.loads(value, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("invalid constant")))
    except (TypeError, ValueError, json.JSONDecodeError):
        return fallback


def stable_pseudonym(namespace: str, value: str, length: int = 16) -> str:
    """Create a one-way, namespace-scoped identifier for synthetic aggregate output."""
    if not isinstance(namespace, str) or not namespace.strip():
        raise ValueError("Pseudonym namespace is required.")
    if not isinstance(value, str) or not value:
        raise ValueError("Pseudonym source must be nonempty text.")
    if isinstance(length, bool) or not isinstance(length, int) or not 8 <= length <= 64:
        raise ValueError("Pseudonym length must be from 8 to 64 characters.")
    return hashlib.sha256(f"{namespace.strip()}:{value}".encode()).hexdigest()[:length]


def normalize_actor(value: str) -> str:
    """Normalize local actor labels for logs while avoiding control characters."""
    if not isinstance(value, str) or not value.strip():
        return "anonymous"
    return bounded_text(value.strip(), 96)


def audit_event_summary(action: str, entity_type: str, entity_id: str) -> dict[str, str]:
    """Return safe identifiers for a compact audit timeline entry."""
    return {
        "action": bounded_text(action, 96),
        "entity_type": bounded_text(entity_type, 64),
        "entity_id": bounded_text(entity_id, 96),
    }


def round_currency(value: float) -> float:
    """Return a two-place display amount using the same half-up monetary rule."""
    return cents(value) / 100.0


def audit_context_size(details: Any) -> int:
    """Measure the sanitized UTF-8 audit payload before writing it to SQLite."""
    return len(safe_json_dump(sanitize_audit_context(details)).encode("utf-8"))
