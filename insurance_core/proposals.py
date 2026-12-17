"""Proposal intake and versioned quote decisions."""

from __future__ import annotations

import json
from typing import Any

from .access import broker_filter
from .models import (
    DomainError,
    Principal,
    ProposalState,
    QuoteDecision,
    row_dict,
    rows_dict,
    transition,
)
from .pricing import calculate_premium, explain_premium
from .underwriting import UNDERWRITING_RULE_VERSION, evaluate_risk
from .util import load_json, new_id, now_utc, record_audit
from .validation import (
    bounded_number,
    email_address,
    phone_number,
    policy_period,
    required_text,
)


def create_proposal(connection: Any, principal: Principal, payload: dict[str, Any]) -> dict[str, Any]:
    product_id = required_text(payload, "product_id", "Product", 32).lower()
    product = row_dict(connection.execute("SELECT * FROM products WHERE id = ? AND active = 1", (product_id,)).fetchone())
    if product is None:
        raise DomainError("An active product is required.", 422, "invalid_product")
    name = required_text(payload, "customer_name", "Insured name", 120)
    email = email_address(payload.get("email"))
    phone = phone_number(payload.get("phone"))
    tax_id = required_text(payload, "tax_id", "Synthetic tax identifier", 32)
    start_date, end_date = policy_period(payload.get("start_date"), payload.get("end_date"))
    insured_value = bounded_number(payload, "insured_value", "Insured value", 100, 10_000_000)
    deductible = bounded_number(payload, "deductible", "Deductible", 0, 100_000)
    risk_score = bounded_number(payload, "risk_score", "Demo risk score", 0, 100, 25)

    broker_id = principal.subject if principal.role == "broker" else payload.get("broker_id")
    if broker_id is not None:
        broker = connection.execute(
            "SELECT id FROM broker_channels WHERE id = ? AND active = 1", (broker_id,)
        ).fetchone()
        if broker is None:
            raise DomainError("Broker channel is not active.", 422, "invalid_broker")
    customer_id = new_id("cus")
    proposal_id = new_id("prop")
    created = now_utc()
    connection.execute(
        "INSERT INTO customers(id,display_name,email,phone,tax_id,created_at) VALUES(?,?,?,?,?,?)",
        (customer_id, name, email, phone, tax_id, created),
    )
    connection.execute(
        "INSERT INTO proposals(id,customer_id,product_id,broker_id,state,start_date,end_date,insured_value,deductible,"
        "risk_score,created_by,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (proposal_id, customer_id, product_id, broker_id, ProposalState.DRAFT.value, start_date, end_date,
         insured_value, deductible, risk_score, principal.subject, created, created),
    )
    available = rows_dict(connection.execute("SELECT * FROM coverages WHERE product_id = ?", (product_id,)))
    selected = payload.get("coverage_ids")
    if selected is None:
        selected = [item["id"] for item in available]
    if not isinstance(selected, list) or not selected:
        raise DomainError("Select at least one coverage.", 422, "validation_error")
    known = {item["id"]: item for item in available}
    normalized_ids = sorted(set(selected))
    if len(normalized_ids) != len(selected) or any(item not in known for item in normalized_ids):
        raise DomainError("Coverage selection contains a duplicate or unknown coverage.", 422, "invalid_coverage")
    missing_required = [item["name"] for item in available if item["required"] and item["id"] not in normalized_ids]
    if missing_required:
        raise DomainError("Required coverages were omitted: " + ", ".join(missing_required), 422, "missing_coverage")
    limits = payload.get("coverage_limits", {})
    if not isinstance(limits, dict):
        raise DomainError("Coverage limits must be an object.", 422, "validation_error")
    for coverage_id in normalized_ids:
        coverage = known[coverage_id]
        selected_limit = bounded_number(
            {"limit": limits.get(coverage_id, coverage["limit_amount"])}, "limit",
            "Selected coverage limit", 1, float(coverage["limit_amount"]),
        )
        connection.execute(
            "INSERT INTO proposal_coverages(proposal_id,coverage_id,selected_limit) VALUES(?,?,?)",
            (proposal_id, coverage_id, selected_limit),
        )
    record_audit(connection, principal, "proposal.created", "proposal", proposal_id,
                 {"product_id": product_id, "broker_id": broker_id, "insured_value": insured_value})
    return get_proposal(connection, principal, proposal_id)


def get_proposal(connection: Any, principal: Principal, proposal_id: str) -> dict[str, Any]:
    row = connection.execute(
        "SELECT p.*, c.display_name AS customer_name, c.email AS customer_email, "
        "c.phone AS customer_phone, c.tax_id AS customer_tax_id, pr.name AS product_name "
        "FROM proposals p JOIN customers c ON c.id=p.customer_id JOIN products pr ON pr.id=p.product_id "
        "WHERE p.id = ?", (proposal_id,),
    ).fetchone()
    proposal = row_dict(row)
    if proposal is None:
        raise DomainError("Proposal was not found.", 404, "not_found")
    if principal.role == "broker" and proposal["broker_id"] != principal.subject:
        raise DomainError("Proposal was not found.", 404, "not_found")
    proposal["coverages"] = rows_dict(connection.execute(
        "SELECT c.id,c.name,c.limit_amount AS maximum_limit,pc.selected_limit "
        "FROM proposal_coverages pc JOIN coverages c ON c.id=pc.coverage_id WHERE pc.proposal_id=? ORDER BY c.name",
        (proposal_id,),
    ))
    proposal["quotes"] = [hydrate_quote(item) for item in rows_dict(
        connection.execute("SELECT * FROM quotes WHERE proposal_id=? ORDER BY created_at", (proposal_id,))
    )]
    return proposal


def list_proposals(connection: Any, principal: Principal, limit: int = 100) -> list[dict[str, Any]]:
    where, params = broker_filter(principal)
    rows = connection.execute(
        "SELECT p.id,p.state,p.product_id,pr.name AS product_name,p.start_date,p.end_date,"
        "p.insured_value,p.created_at,c.display_name AS customer_name,"
        "q.id AS quote_id,q.decision AS quote_decision,q.premium AS quote_premium "
        "FROM proposals p "
        "JOIN products pr ON pr.id=p.product_id JOIN customers c ON c.id=p.customer_id "
        "LEFT JOIN quotes q ON q.id=(SELECT q2.id FROM quotes q2 WHERE q2.proposal_id=p.id "
        "ORDER BY q2.created_at DESC,q2.id DESC LIMIT 1) "
        f"WHERE {where} ORDER BY p.created_at DESC LIMIT ?", (*params, limit),
    )
    return rows_dict(rows)


def get_quote(connection: Any, principal: Principal, quote_id: str) -> dict[str, Any]:
    quote = row_dict(connection.execute("SELECT * FROM quotes WHERE id=?", (quote_id,)).fetchone())
    if quote is None:
        raise DomainError("Quote was not found.", 404, "not_found")
    proposal = row_dict(connection.execute(
        "SELECT id,broker_id FROM proposals WHERE id=?", (quote["proposal_id"],)
    ).fetchone())
    if proposal is None or (principal.role == "broker" and proposal["broker_id"] != principal.subject):
        raise DomainError("Quote was not found.", 404, "not_found")
    result = hydrate_quote(quote)
    return result


def make_quote(connection: Any, principal: Principal, proposal_id: str) -> dict[str, Any]:
    proposal_row = connection.execute("SELECT * FROM proposals WHERE id=?", (proposal_id,)).fetchone()
    proposal = row_dict(proposal_row)
    if proposal is None:
        raise DomainError("Proposal was not found.", 404, "not_found")
    if principal.role == "broker" and proposal["broker_id"] != principal.subject:
        raise DomainError("Proposal was not found.", 404, "not_found")
    current = ProposalState(proposal["state"])
    if current != ProposalState.DRAFT:
        raise DomainError("Only draft proposals can be quoted.", 409, "invalid_state_transition")
    product = row_dict(connection.execute("SELECT * FROM products WHERE id=?", (proposal["product_id"],)).fetchone())
    coverage_rows = rows_dict(connection.execute(
        "SELECT c.*,pc.selected_limit FROM proposal_coverages pc JOIN coverages c ON c.id=pc.coverage_id "
        "WHERE pc.proposal_id=? ORDER BY c.id", (proposal_id,),
    ))
    premium = calculate_premium(product or {}, proposal, coverage_rows)
    decision = evaluate_risk(proposal, product or {})
    factors = {"premium": premium, "underwriting": decision}
    quote_id = new_id("quote")
    created = now_utc()
    version = (
        f"rating:{premium['rule_version']};underwriting:{UNDERWRITING_RULE_VERSION};"
        f"profile:{decision['profile_id']}:{decision['profile_rule_version']}"
    )
    connection.execute(
        "INSERT INTO quotes(id,proposal_id,premium,decision,factors_json,rule_version,decision_reason,created_at) "
        "VALUES(?,?,?,?,?,?,?,?)",
        (quote_id, proposal_id, premium["premium"], decision["decision"],
         json.dumps(factors, ensure_ascii=False, sort_keys=True), version, decision["reason"], created),
    )
    connection.execute("UPDATE proposals SET state=?,updated_at=? WHERE id=?",
                       (transition(current, ProposalState.QUOTED, {current: {ProposalState.QUOTED}}), created, proposal_id))
    record_audit(connection, principal, "quote.created", "quote", quote_id,
                 {"proposal_id": proposal_id, "decision": decision["decision"], "rule_version": version})
    return hydrate_quote(row_dict(connection.execute("SELECT * FROM quotes WHERE id=?", (quote_id,)).fetchone()) or {})


def decide_quote(connection: Any, principal: Principal, quote_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    quote = row_dict(connection.execute("SELECT * FROM quotes WHERE id=?", (quote_id,)).fetchone())
    if quote is None:
        raise DomainError("Quote was not found.", 404, "not_found")
    if quote["decision"] != QuoteDecision.REFERRED.value:
        raise DomainError("Only referred quotes need a manual underwriting decision.", 409, "invalid_state")
    decision = payload.get("decision")
    if decision not in {QuoteDecision.APPROVED.value, QuoteDecision.DECLINED.value}:
        raise DomainError("Manual decision must be APPROVED or DECLINED.", 422, "validation_error")
    rationale = required_text(payload, "rationale", "Decision rationale", 400)
    details = load_json(quote["factors_json"], {})
    details["manual_decision"] = {
        "decision": decision,
        "rationale": rationale,
        "actor": principal.subject,
        "role": principal.role,
        "at": now_utc(),
        "rule_version": UNDERWRITING_RULE_VERSION,
        "profile_id": details.get("underwriting", {}).get("profile_id"),
        "profile_rule_version": details.get("underwriting", {}).get("profile_rule_version"),
    }
    connection.execute(
        "UPDATE quotes SET decision=?,decision_reason=?,decided_by=?,factors_json=? WHERE id=?",
        (decision, rationale, principal.subject, json.dumps(details, ensure_ascii=False, sort_keys=True), quote_id),
    )
    record_audit(connection, principal, "quote.manual_decision", "quote", quote_id,
                 {"decision": decision, "rationale": rationale, "rule_version": UNDERWRITING_RULE_VERSION,
                  "profile_id": details["manual_decision"]["profile_id"],
                  "profile_rule_version": details["manual_decision"]["profile_rule_version"]})
    quote.update({"decision": decision, "decision_reason": rationale, "decided_by": principal.subject,
                  "factors_json": json.dumps(details)})
    return hydrate_quote(quote)


def hydrate_quote(quote: dict[str, Any]) -> dict[str, Any]:
    quote["factors"] = load_json(quote.pop("factors_json", "{}"), {})
    premium = quote["factors"].get("premium", {})
    if premium and premium.get("factors"):
        premium.setdefault("premium", quote.get("premium", 0))
        premium.setdefault("technical_premium", quote.get("premium", 0))
        quote["premium_explanation"] = explain_premium(premium)
    return quote
