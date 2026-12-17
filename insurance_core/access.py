"""Demo credentials, role permissions, and response-level privacy controls."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .models import DomainError, Principal


@dataclass(frozen=True)
class DemoAccount:
    token: str
    subject: str
    role: str
    scopes: frozenset[str]


ROLE_SCOPES: dict[str, frozenset[str]] = {
    "operator": frozenset({
        "product.read", "product.write", "proposal.read", "proposal.create", "quote.create",
        "quote.decide", "policy.read", "policy.issue", "policy.change", "billing.read",
        "billing.pay", "claim.read", "claim.create", "claim.analyze", "claim.decide",
        "claim.pay", "claim.close", "document.manage", "task.manage", "reserve.manage",
        "fraud.read", "reinsurance.manage", "broker.manage", "service.manage", "report.read",
        "audit.read", "customer.pii",
    }),
    "underwriter": frozenset({
        "product.read", "proposal.read", "quote.create", "quote.decide", "policy.read",
        "policy.issue", "policy.change", "billing.read", "claim.read", "report.read", "customer.pii",
    }),
    "broker": frozenset({
        "product.read", "proposal.read", "proposal.create", "quote.create", "policy.read",
        "billing.read", "claim.create", "claim.read", "document.manage", "service.manage",
    }),
    "adjuster": frozenset({
        "policy.read", "claim.read", "claim.analyze", "claim.decide", "claim.pay", "claim.close",
        "document.manage", "task.manage", "reserve.manage", "fraud.read", "customer.pii",
    }),
    "actuary": frozenset({"product.read", "policy.read", "claim.read", "report.read"}),
    "support": frozenset({
        "policy.read", "billing.read", "claim.read", "service.manage", "document.manage",
    }),
}


DEMO_ACCOUNTS: dict[str, DemoAccount] = {
    "operator-demo": DemoAccount("operator-demo", "ops-demo", "operator", ROLE_SCOPES["operator"]),
    "underwriter-demo": DemoAccount("underwriter-demo", "uw-demo", "underwriter", ROLE_SCOPES["underwriter"]),
    "broker-north-demo": DemoAccount("broker-north-demo", "broker-north", "broker", ROLE_SCOPES["broker"]),
    "broker-south-demo": DemoAccount("broker-south-demo", "broker-south", "broker", ROLE_SCOPES["broker"]),
    "adjuster-demo": DemoAccount("adjuster-demo", "adjuster-demo", "adjuster", ROLE_SCOPES["adjuster"]),
    "actuary-demo": DemoAccount("actuary-demo", "actuary-demo", "actuary", ROLE_SCOPES["actuary"]),
    "support-demo": DemoAccount("support-demo", "support-demo", "support", ROLE_SCOPES["support"]),
}


def authenticate(header: str | None) -> Principal:
    if not header or not header.startswith("Bearer "):
        raise DomainError("A demo bearer token is required.", 401, "authentication_required")
    token = header[7:].strip()
    account = DEMO_ACCOUNTS.get(token)
    if account is None:
        raise DomainError("The supplied demo token is not recognized.", 401, "invalid_token")
    return Principal(account.token, account.subject, account.role, account.scopes)


def require_scope(principal: Principal, scope: str) -> None:
    require_all_scopes(principal, {scope})


def require_all_scopes(principal: Principal, required: set[str] | frozenset[str]) -> None:
    """Fail closed unless the principal holds every scope required by a command."""
    missing = set(required) - principal.scopes
    if missing:
        raise DomainError("Your role is not allowed to perform this operation.", 403, "forbidden")


def require_any_scope(principal: Principal, acceptable: set[str] | frozenset[str]) -> None:
    """Authorize read surfaces where one of several explicit business roles is valid."""
    if not acceptable.intersection(principal.scopes):
        raise DomainError("Your role is not allowed to view this information.", 403, "forbidden")


def permission_catalog() -> list[dict[str, Any]]:
    """Expose role scope names without publishing any account tokens or secrets."""
    labels = {
        "operator": "Operations administrator",
        "underwriter": "Human underwriting reviewer",
        "broker": "Broker channel user",
        "adjuster": "Claims adjuster",
        "actuary": "Portfolio reporting user",
        "support": "Policyholder support user",
    }
    return [
        {"role": role, "label": labels[role], "scopes": sorted(scopes),
         "demo_only": True}
        for role, scopes in sorted(ROLE_SCOPES.items())
    ]


def broker_filter(principal: Principal, table_alias: str = "p") -> tuple[str, tuple[Any, ...]]:
    """Build a query filter for broker-owned proposals and their derived records."""
    if principal.role != "broker":
        return "1 = 1", ()
    return f"{table_alias}.broker_id = ?", (principal.subject,)


def protect_customer_fields(principal: Principal, record: dict[str, Any]) -> dict[str, Any]:
    protected = dict(record)
    if "customer_name" in protected and "customer.pii" not in principal.scopes:
        protected["customer_name"] = "Insured " + str(protected.get("id", "record"))[-6:]
    if "customer_email" in protected and "customer.pii" not in principal.scopes:
        protected["customer_email"] = _mask_email(str(protected["customer_email"]))
    if "customer_phone" in protected and "customer.pii" not in principal.scopes:
        protected["customer_phone"] = "[REDACTED]"
    if "customer_tax_id" in protected and "customer.pii" not in principal.scopes:
        protected["customer_tax_id"] = _mask_identifier(str(protected["customer_tax_id"]))
    return protected


def _mask_email(value: str) -> str:
    name, separator, domain = value.partition("@")
    if not separator:
        return "[REDACTED]"
    return (name[:1] + "***@" + domain) if name else "***@" + domain


def _mask_identifier(value: str) -> str:
    if len(value) < 4:
        return "[REDACTED]"
    return "*" * (len(value) - 4) + value[-4:]


def principal_summary(principal: Principal) -> dict[str, Any]:
    """Return a safe identity summary suitable for audit UI, never including the token."""
    return {
        "subject": principal.subject,
        "role": principal.role,
        "scope_count": len(principal.scopes),
        "scopes": sorted(principal.scopes),
        "credential_display": "demo token hidden",
    }
