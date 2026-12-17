"""Shared domain vocabulary and state transition rules."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class DomainError(Exception):
    """A safe, user-facing business error with an HTTP status code."""

    def __init__(self, message: str, status: int = 400, code: str = "invalid_request") -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code


class ProposalState(StrEnum):
    DRAFT = "DRAFT"
    QUOTED = "QUOTED"
    ISSUED = "ISSUED"
    WITHDRAWN = "WITHDRAWN"


class QuoteDecision(StrEnum):
    APPROVED = "APPROVED"
    REFERRED = "REFERRED"
    DECLINED = "DECLINED"


class PolicyState(StrEnum):
    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
    RENEWED = "RENEWED"


class ClaimState(StrEnum):
    REPORTED = "REPORTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    NEEDS_INFORMATION = "NEEDS_INFORMATION"
    APPROVED = "APPROVED"
    DENIED = "DENIED"
    PAYMENT_SIMULATED = "PAYMENT_SIMULATED"
    CLOSED = "CLOSED"


class TaskState(StrEnum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class Principal:
    token: str
    subject: str
    role: str
    scopes: frozenset[str]


@dataclass(frozen=True)
class PremiumFactor:
    key: str
    label: str
    input_value: Any
    multiplier: float
    contribution: float


@dataclass(frozen=True)
class DecisionFactor:
    code: str
    outcome: str
    explanation: str
    observed_value: Any
    rule_version: str

    def as_dict(self) -> dict[str, Any]:
        """Serialize a decision factor without dropping the rule version context."""
        return {
            "code": self.code,
            "outcome": self.outcome,
            "explanation": self.explanation,
            "observed_value": self.observed_value,
            "rule_version": self.rule_version,
        }


@dataclass(frozen=True)
class IdempotencyOutcome:
    status_code: int
    response: Any
    replayed: bool

    def as_tuple(self) -> tuple[int, Any, bool]:
        """Match the HTTP command boundary's return contract."""
        return self.status_code, self.response, self.replayed


PROPOSAL_TRANSITIONS = {
    ProposalState.DRAFT: {ProposalState.QUOTED, ProposalState.WITHDRAWN},
    ProposalState.QUOTED: {ProposalState.ISSUED, ProposalState.WITHDRAWN},
    ProposalState.ISSUED: set(),
    ProposalState.WITHDRAWN: set(),
}

POLICY_TRANSITIONS = {
    PolicyState.ACTIVE: {PolicyState.CANCELLED, PolicyState.EXPIRED, PolicyState.RENEWED},
    PolicyState.CANCELLED: set(),
    PolicyState.EXPIRED: set(),
    PolicyState.RENEWED: set(),
}

CLAIM_TRANSITIONS = {
    ClaimState.REPORTED: {ClaimState.UNDER_REVIEW},
    ClaimState.UNDER_REVIEW: {
        ClaimState.NEEDS_INFORMATION,
        ClaimState.APPROVED,
        ClaimState.DENIED,
    },
    ClaimState.NEEDS_INFORMATION: {ClaimState.UNDER_REVIEW},
    ClaimState.APPROVED: {ClaimState.PAYMENT_SIMULATED},
    ClaimState.DENIED: {ClaimState.CLOSED},
    ClaimState.PAYMENT_SIMULATED: {ClaimState.CLOSED},
    ClaimState.CLOSED: set(),
}


def transition(current: StrEnum, target: StrEnum, allowed: dict[StrEnum, set[StrEnum]]) -> str:
    """Validate a state change and return the target's persisted representation."""
    permitted = allowed.get(current, set())
    if target not in permitted:
        choices = ", ".join(sorted(item.value for item in permitted)) or "none"
        raise DomainError(
            f"Cannot move from {current.value} to {target.value}; allowed next states: {choices}.",
            409,
            "invalid_state_transition",
        )
    return target.value


def row_dict(row: Any) -> dict[str, Any] | None:
    """Convert a SQLite row to a regular dictionary without leaking cursor objects."""
    if row is None:
        return None
    return {key: row[key] for key in row.keys()}


def rows_dict(rows: Any) -> list[dict[str, Any]]:
    """Convert fetched SQLite rows into JSON-ready dictionaries."""
    return [row_dict(row) or {} for row in rows]


def require_state(value: str, enum_type: type[StrEnum], field: str) -> StrEnum:
    """Parse a persisted state while converting bad input to a domain error."""
    try:
        return enum_type(value)
    except ValueError as exc:
        raise DomainError(f"Unknown {field} state '{value}'.", 400, "invalid_state") from exc
