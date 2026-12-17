"""Authenticated local JSON API and idempotent command boundary."""

from __future__ import annotations

import json
import logging
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

from . import billing, claims, documents, operations, policies, proposals, reports
from .access import permission_catalog, protect_customer_fields, require_scope
from .catalog import (
    create_broker,
    create_product,
    get_product,
    list_brokers,
    list_products,
    update_product,
)
from .models import DomainError, Principal, row_dict, rows_dict
from .store import Database
from .underwriting import rule_catalog
from .underwriting_profiles import (
    evaluate_profile,
    get_profile,
    list_profiles,
    profile_metadata,
)
from .util import now_utc, stable_hash
from .validation import dump_json

ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
IDEMPOTENCY_RE = re.compile(r"^[A-Za-z0-9._:-]{8,100}$")
LOGGER = logging.getLogger("insurance_core.api")


class OperationsApplication:
    """Route API calls and guard all writes with authorization and idempotency."""

    def __init__(self, database: Database, static_root: Path) -> None:
        self.database = database
        self.static_root = static_root

    def mutate(
        self,
        principal: Principal,
        path: str,
        key: str | None,
        payload: dict[str, Any],
        action: Callable[[Any], tuple[int, Any]],
    ) -> tuple[int, Any, bool]:
        if not key or not IDEMPOTENCY_RE.fullmatch(key):
            raise DomainError("Mutations require an Idempotency-Key of 8 to 100 safe characters.", 400,
                              "idempotency_key_required")
        digest = stable_hash(dump_json(payload))
        with self.database.transaction() as connection:
            prior = row_dict(connection.execute(
                "SELECT request_hash,status_code,response_json FROM idempotency_records "
                "WHERE actor=? AND route=? AND key=?", (principal.subject, path, key),
            ).fetchone())
            if prior is not None:
                if prior["request_hash"] != digest:
                    raise DomainError("This idempotency key was already used with a different request.", 409,
                                      "idempotency_conflict")
                return int(prior["status_code"]), json.loads(prior["response_json"]), True
            status, response = action(connection)
            connection.execute(
                "INSERT INTO idempotency_records(actor,route,key,request_hash,status_code,response_json,created_at) "
                "VALUES(?,?,?,?,?,?,?)",
                (principal.subject, path, key, digest, status,
                 json.dumps(response, ensure_ascii=False, sort_keys=True), now_utc()),
            )
            return status, response, False

    def handle(self, method: str, target: str, principal: Principal, payload: dict[str, Any],
               connection: Any | None = None) -> tuple[int, Any]:
        parsed = urlsplit(target)
        path = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query, keep_blank_values=False)
        if connection is None:
            with self.database.read() as read_connection:
                return self.handle(method, target, principal, payload, read_connection)

        if method == "GET" and path == "/api/overview":
            require_scope(principal, "policy.read")
            return 200, reports.overview(connection, principal)
        if method == "GET" and path == "/api/products":
            require_scope(principal, "product.read")
            return 200, list_products(connection)
        if method == "POST" and path == "/api/products":
            require_scope(principal, "product.write")
            return 201, create_product(connection, principal, payload)
        match = re.fullmatch(r"/api/products/([^/]+)", path)
        if match and method == "GET":
            require_scope(principal, "product.read")
            return 200, get_product(connection, _identifier(match.group(1)))
        if match and method == "PUT":
            require_scope(principal, "product.write")
            return 200, update_product(connection, principal, _identifier(match.group(1)), payload)
        if method == "GET" and path == "/api/security/roles":
            require_scope(principal, "policy.read")
            return 200, permission_catalog()
        if method == "GET" and path == "/api/rules/underwriting":
            require_scope(principal, "quote.create")
            return 200, rule_catalog()
        if method == "GET" and path == "/api/rules/profiles/meta":
            require_scope(principal, "quote.create")
            return 200, profile_metadata()
        if method == "GET" and path == "/api/rules/profiles":
            require_scope(principal, "quote.create")
            try:
                return 200, list_profiles(
                    offset=_offset(query), limit=_limit(query), family=query.get("family", [None])[0]
                )
            except ValueError as error:
                raise DomainError(str(error), 422, "invalid_profile_filter") from error
        match = re.fullmatch(r"/api/rules/profiles/([^/]+)/evaluate", path)
        if match and method == "POST":
            require_scope(principal, "quote.create")
            try:
                return 200, evaluate_profile(match.group(1), payload)
            except ValueError as error:
                raise DomainError(str(error), 422, "invalid_profile_input") from error
        match = re.fullmatch(r"/api/rules/profiles/([^/]+)", path)
        if match and method == "GET":
            require_scope(principal, "quote.create")
            try:
                return 200, get_profile(match.group(1))
            except ValueError as error:
                raise DomainError(str(error), 404, "profile_not_found") from error
        if method == "GET" and path == "/api/brokers":
            require_scope(principal, "product.read")
            return 200, list_brokers(connection)
        if method == "POST" and path == "/api/brokers":
            require_scope(principal, "broker.manage")
            return 201, create_broker(connection, principal, payload)

        if method == "GET" and path == "/api/proposals":
            require_scope(principal, "proposal.read")
            return 200, [protect_customer_fields(principal, item)
                         for item in proposals.list_proposals(connection, principal, _limit(query))]
        if method == "POST" and path == "/api/proposals":
            require_scope(principal, "proposal.create")
            created = proposals.create_proposal(connection, principal, payload)
            return 201, protect_customer_fields(principal, created)
        match = re.fullmatch(r"/api/proposals/([^/]+)", path)
        if match and method == "GET":
            require_scope(principal, "proposal.read")
            item = proposals.get_proposal(connection, principal, _identifier(match.group(1)))
            return 200, protect_customer_fields(principal, item)
        match = re.fullmatch(r"/api/quotes/([^/]+)", path)
        if match and method == "GET":
            require_scope(principal, "proposal.read")
            return 200, proposals.get_quote(connection, principal, _identifier(match.group(1)))
        match = re.fullmatch(r"/api/proposals/([^/]+)/quote", path)
        if match and method == "POST":
            require_scope(principal, "quote.create")
            return 201, proposals.make_quote(connection, principal, _identifier(match.group(1)))
        match = re.fullmatch(r"/api/quotes/([^/]+)/decision", path)
        if match and method == "POST":
            require_scope(principal, "quote.decide")
            return 200, proposals.decide_quote(connection, principal, _identifier(match.group(1)), payload)
        match = re.fullmatch(r"/api/quotes/([^/]+)/issue", path)
        if match and method == "POST":
            require_scope(principal, "policy.issue")
            result = policies.issue_policy(connection, principal, _identifier(match.group(1)))
            result["policy"] = protect_customer_fields(principal, result["policy"])
            return 201, result

        if method == "GET" and path == "/api/policies":
            require_scope(principal, "policy.read")
            return 200, [protect_customer_fields(principal, item)
                         for item in policies.list_policies(connection, principal, _limit(query))]
        match = re.fullmatch(r"/api/policies/([^/]+)", path)
        if match and method == "GET":
            require_scope(principal, "policy.read")
            item = policies.get_policy(connection, principal, _identifier(match.group(1)))
            return 200, protect_customer_fields(principal, item)
        match = re.fullmatch(r"/api/policies/([^/]+)/endorse", path)
        if match and method == "POST":
            require_scope(principal, "policy.change")
            return 200, policies.endorse_policy(connection, principal, _identifier(match.group(1)), payload)
        match = re.fullmatch(r"/api/policies/([^/]+)/renew", path)
        if match and method == "POST":
            require_scope(principal, "policy.change")
            return 201, policies.renew_policy(connection, principal, _identifier(match.group(1)))
        match = re.fullmatch(r"/api/policies/([^/]+)/cancel", path)
        if match and method == "POST":
            require_scope(principal, "policy.change")
            return 200, policies.cancel_policy(connection, principal, _identifier(match.group(1)), payload)

        if method == "GET" and path == "/api/billing/invoices":
            require_scope(principal, "billing.read")
            return 200, billing.list_invoices(connection, principal, _limit(query))
        match = re.fullmatch(r"/api/billing/invoices/([^/]+)", path)
        if match and method == "GET":
            require_scope(principal, "billing.read")
            return 200, billing.get_invoice(connection, principal, _identifier(match.group(1)))
        if method == "GET" and path == "/api/reports/billing":
            require_scope(principal, "billing.read")
            return 200, reports.billing_summary(connection, principal)
        match = re.fullmatch(r"/api/installments/([^/]+)/pay", path)
        if match and method == "POST":
            require_scope(principal, "billing.pay")
            return 200, billing.simulate_installment_payment(connection, principal, _identifier(match.group(1)))

        if method == "GET" and path == "/api/claims":
            require_scope(principal, "claim.read")
            return 200, claims.list_claims(connection, principal, _limit(query))
        if method == "POST" and path == "/api/claims":
            require_scope(principal, "claim.create")
            return 201, _claim_view(principal, claims.report_claim(connection, principal, payload))
        match = re.fullmatch(r"/api/claims/([^/]+)", path)
        if match and method == "GET":
            require_scope(principal, "claim.read")
            item = claims.get_claim(connection, principal, _identifier(match.group(1)))
            return 200, _claim_view(principal, item)
        match = re.fullmatch(r"/api/claims/([^/]+)/analyze", path)
        if match and method == "POST":
            require_scope(principal, "claim.analyze")
            return 200, claims.analyze_claim(connection, principal, _identifier(match.group(1)), payload)
        match = re.fullmatch(r"/api/claims/([^/]+)/decision", path)
        if match and method == "POST":
            require_scope(principal, "claim.decide")
            return 200, claims.decide_claim(connection, principal, _identifier(match.group(1)), payload)
        match = re.fullmatch(r"/api/claims/([^/]+)/simulate-payment", path)
        if match and method == "POST":
            require_scope(principal, "claim.pay")
            return 200, claims.simulate_claim_payment(connection, principal, _identifier(match.group(1)))
        match = re.fullmatch(r"/api/claims/([^/]+)/close", path)
        if match and method == "POST":
            require_scope(principal, "claim.close")
            return 200, claims.close_claim(connection, principal, _identifier(match.group(1)), payload)

        if method == "POST" and path == "/api/documents":
            require_scope(principal, "document.manage")
            return 201, documents.register_document(connection, principal, payload)
        if method == "GET" and path == "/api/documents":
            require_scope(principal, "document.manage")
            claim_id = query.get("claim_id", [None])[0]
            policy_id = query.get("policy_id", [None])[0]
            if bool(claim_id) == bool(policy_id):
                raise DomainError("Provide exactly one claim_id or policy_id query parameter.", 422,
                                  "validation_error")
            return 200, documents.list_documents(connection, principal, claim_id, policy_id)
        match = re.fullmatch(r"/api/documents/([^/]+)", path)
        if match and method == "GET":
            require_scope(principal, "document.manage")
            return 200, documents.get_document(connection, principal, _identifier(match.group(1)))

        if method == "GET" and path == "/api/adjuster-tasks":
            require_scope(principal, "task.manage")
            return 200, operations.list_tasks(connection, query.get("state", [None])[0], _limit(query))
        match = re.fullmatch(r"/api/adjuster-tasks/([^/]+)", path)
        if match and method == "PATCH":
            require_scope(principal, "task.manage")
            return 200, operations.update_task(connection, principal, _identifier(match.group(1)), payload)
        match = re.fullmatch(r"/api/claims/([^/]+)/reserves", path)
        if match and method == "POST":
            require_scope(principal, "reserve.manage")
            return 201, operations.add_reserve(connection, principal, _identifier(match.group(1)), payload)
        if method == "GET" and path == "/api/fraud-signals":
            require_scope(principal, "fraud.read")
            return 200, operations.list_fraud_signals(connection, _limit(query, 200))

        if method == "GET" and path == "/api/reinsurance":
            require_scope(principal, "report.read")
            return 200, operations.list_treaties(connection)
        if method == "POST" and path == "/api/reinsurance":
            require_scope(principal, "reinsurance.manage")
            return 201, operations.create_treaty(connection, principal, payload)
        if method == "GET" and path == "/api/service-cases":
            require_scope(principal, "service.manage")
            return 200, [protect_customer_fields(principal, item)
                         for item in operations.list_service_cases(connection, principal, _limit(query))]
        if method == "POST" and path == "/api/service-cases":
            require_scope(principal, "service.manage")
            return 201, operations.create_service_case(connection, principal, payload)
        match = re.fullmatch(r"/api/service-cases/([^/]+)", path)
        if match and method == "PATCH":
            require_scope(principal, "service.manage")
            return 200, operations.update_service_case(connection, principal, _identifier(match.group(1)), payload)

        if method == "GET" and path == "/api/reports/actuarial":
            require_scope(principal, "report.read")
            return 200, reports.actuarial_summary(connection, principal)
        if method == "GET" and path == "/api/audit":
            require_scope(principal, "audit.read")
            rows = rows_dict(connection.execute(
                "SELECT id,actor,role,action,entity_type,entity_id,details_json,created_at "
                "FROM audit_events ORDER BY created_at DESC LIMIT ?", (_limit(query, 250),),
            ))
            for event in rows:
                event["details"] = json.loads(event.pop("details_json"))
            return 200, rows
        if path.startswith("/api/"):
            raise DomainError("API route was not found.", 404, "not_found")
        raise DomainError("Resource was not found.", 404, "not_found")


def _identifier(value: str) -> str:
    if not ID_RE.fullmatch(value):
        raise DomainError("Resource identifier has an invalid format.", 400, "invalid_identifier")
    return value


def _offset(query: dict[str, list[str]]) -> int:
    """Parse a nonnegative profile page offset with a consistent API error."""
    raw = query.get("offset", ["0"])[0]
    try:
        value = int(raw)
    except ValueError as error:
        raise DomainError("Offset must be a whole number.", 422, "validation_error") from error
    if value < 0:
        raise DomainError("Offset cannot be negative.", 422, "validation_error")
    return value


def _limit(query: dict[str, list[str]], maximum: int = 100) -> int:
    raw = query.get("limit", [str(maximum)])[0]
    try:
        value = int(raw)
    except ValueError as exc:
        raise DomainError("Limit must be a whole number.", 422, "validation_error") from exc
    if value < 1 or value > maximum:
        raise DomainError(f"Limit must be from 1 to {maximum}.", 422, "validation_error")
    return value


def account_options() -> list[dict[str, str]]:
    return [{"role": item["role"], "label": item["label"]}
            for item in permission_catalog()]


def _claim_view(principal: Principal, claim: dict[str, Any]) -> dict[str, Any]:
    """Remove internal claim artifacts from customer-service and broker views."""
    view = protect_customer_fields(principal, claim)
    if "fraud.read" not in principal.scopes:
        view.pop("fraud_signals", None)
    if "reserve.manage" not in principal.scopes:
        view.pop("reserves", None)
    if "task.manage" not in principal.scopes:
        view.pop("tasks", None)
    if "claim.analyze" not in principal.scopes:
        analysis = view.get("analysis")
        if isinstance(analysis, dict):
            view["analysis"] = {
                key: analysis[key] for key in ("rule_version", "manual_decision_required")
                if key in analysis
            }
    return view
