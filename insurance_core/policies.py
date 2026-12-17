"""Policy issue, endorsement, renewal intake, and cancellation workflows."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from .billing import create_invoice_schedule
from .models import DomainError, PolicyState, Principal, row_dict, rows_dict
from .util import new_id, now_utc, record_audit
from .validation import bounded_number, required_text


def issue_policy(connection: Any, principal: Principal, quote_id: str) -> dict[str, Any]:
    quote = row_dict(connection.execute("SELECT * FROM quotes WHERE id=?", (quote_id,)).fetchone())
    if quote is None:
        raise DomainError("Quote was not found.", 404, "not_found")
    proposal = row_dict(connection.execute("SELECT * FROM proposals WHERE id=?", (quote["proposal_id"],)).fetchone())
    if proposal is None:
        raise DomainError("Proposal was not found.", 404, "not_found")
    if principal.role == "broker" and proposal["broker_id"] != principal.subject:
        raise DomainError("Quote was not found.", 404, "not_found")
    if quote["decision"] != "APPROVED":
        raise DomainError("Only approved quotes can be issued.", 409, "quote_not_approved")
    if proposal["state"] != "QUOTED":
        raise DomainError("Proposal must be quoted before issue.", 409, "invalid_state_transition")
    existing = connection.execute("SELECT id FROM policies WHERE proposal_id=?", (proposal["id"],)).fetchone()
    if existing:
        raise DomainError("A policy already exists for this proposal.", 409, "already_issued")
    current = PolicyState.ACTIVE
    created = now_utc()
    policy_id = new_id("pol")
    policy_number = f"ICP-{date.today().year}-{new_id('N').split('_', 1)[1].upper()}"
    version = quote["rule_version"]
    connection.execute(
        "INSERT INTO policies(id,policy_number,proposal_id,customer_id,product_id,quote_id,state,premium,"
        "start_date,end_date,rule_version,issued_at,updated_at,renewed_from) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (policy_id, policy_number, proposal["id"], proposal["customer_id"], proposal["product_id"], quote_id,
         current.value, quote["premium"], proposal["start_date"], proposal["end_date"], version, created,
         created, proposal.get("renewed_from")),
    )
    connection.execute("UPDATE proposals SET state='ISSUED',updated_at=? WHERE id=?", (created, proposal["id"]))
    if proposal.get("renewed_from"):
        connection.execute("UPDATE policies SET state='RENEWED',updated_at=? WHERE id=? AND state IN ('ACTIVE','EXPIRED')",
                           (created, proposal["renewed_from"]))
    invoice = create_invoice_schedule(connection, policy_id, float(quote["premium"]), proposal["start_date"])
    allocation = _allocate_reinsurance(
        connection, policy_id, float(quote["premium"]), float(proposal["insured_value"])
    )
    record_audit(connection, principal, "policy.issued", "policy", policy_id,
                 {"policy_number": policy_number, "quote_id": quote_id, "rule_version": version})
    return {"policy": get_policy(connection, principal, policy_id), "invoice": invoice, "reinsurance": allocation}


def get_policy(connection: Any, principal: Principal, policy_id: str) -> dict[str, Any]:
    policy = row_dict(connection.execute(
        "SELECT p.*,c.display_name AS customer_name,c.email AS customer_email,c.phone AS customer_phone,"
        "c.tax_id AS customer_tax_id,pr.name AS product_name,q.broker_id FROM policies p "
        "JOIN customers c ON c.id=p.customer_id JOIN products pr ON pr.id=p.product_id "
        "JOIN proposals q ON q.id=p.proposal_id WHERE p.id=?", (policy_id,),
    ).fetchone())
    if policy is None:
        raise DomainError("Policy was not found.", 404, "not_found")
    if principal.role == "broker" and policy["broker_id"] != principal.subject:
        raise DomainError("Policy was not found.", 404, "not_found")
    policy["broker_id"] = policy.pop("broker_id")
    policy["endorsements"] = rows_dict(connection.execute(
        "SELECT id,description,premium_delta,reason,created_by,created_at FROM endorsements "
        "WHERE policy_id=? ORDER BY created_at", (policy_id,),
    ))
    policy["invoices"] = rows_dict(connection.execute(
        "SELECT id,total,state,created_at FROM invoices WHERE policy_id=? ORDER BY created_at", (policy_id,),
    ))
    return policy


def list_policies(connection: Any, principal: Principal, limit: int = 100) -> list[dict[str, Any]]:
    query = (
        "SELECT p.id,p.policy_number,p.state,p.premium,p.start_date,p.end_date,p.rule_version,"
        "c.display_name AS customer_name,pr.name AS product_name "
        "FROM policies p JOIN customers c ON c.id=p.customer_id JOIN products pr ON pr.id=p.product_id "
    )
    params: tuple[Any, ...] = (limit,)
    if principal.role == "broker":
        query += "JOIN proposals q ON q.id=p.proposal_id WHERE q.broker_id=? "
        params = (principal.subject, limit)
    query += "ORDER BY p.issued_at DESC LIMIT ?"
    return rows_dict(connection.execute(query, params))


def endorse_policy(connection: Any, principal: Principal, policy_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    policy = _owned_policy(connection, principal, policy_id)
    if policy["state"] != PolicyState.ACTIVE.value:
        raise DomainError("Only active policies can be endorsed.", 409, "invalid_state")
    description = required_text(payload, "description", "Endorsement description", 180)
    reason = required_text(payload, "reason", "Endorsement reason", 300)
    delta = bounded_number(payload, "premium_delta", "Premium change", -float(policy["premium"]), 250_000, 0)
    endorsement_id = new_id("end")
    created = now_utc()
    revised = round(float(policy["premium"]) + delta, 2)
    connection.execute(
        "INSERT INTO endorsements(id,policy_id,description,premium_delta,reason,created_by,created_at) "
        "VALUES(?,?,?,?,?,?,?)", (endorsement_id, policy_id, description, delta, reason, principal.subject, created),
    )
    connection.execute("UPDATE policies SET premium=?,updated_at=? WHERE id=?", (revised, created, policy_id))
    adjustment_invoice = None
    if delta > 0:
        adjustment_invoice = create_invoice_schedule(
            connection, policy_id, round(delta, 2), date.today().isoformat(), count=1
        )
    elif delta < 0:
        adjustment_invoice = {"id": new_id("credit"), "total": round(delta, 2), "state": "CREDIT"}
        connection.execute("INSERT INTO invoices(id,policy_id,total,state,created_at) VALUES(?,?,?,'CREDIT',?)",
                           (adjustment_invoice["id"], policy_id, round(delta, 2), created))
    record_audit(connection, principal, "policy.endorsed", "policy", policy_id,
                 {"endorsement_id": endorsement_id, "premium_delta": delta, "reason": reason})
    return {"endorsement_id": endorsement_id, "policy_id": policy_id, "premium_delta": delta,
            "revised_premium": revised, "adjustment_invoice": adjustment_invoice, "state": "ACTIVE"}


def renew_policy(connection: Any, principal: Principal, policy_id: str) -> dict[str, Any]:
    policy = _owned_policy(connection, principal, policy_id)
    if policy["state"] not in {PolicyState.ACTIVE.value, PolicyState.EXPIRED.value}:
        raise DomainError("Only active or expired policies can start a renewal.", 409, "invalid_state")
    existing = connection.execute("SELECT id FROM proposals WHERE renewed_from=? AND state!='WITHDRAWN'",
                                  (policy_id,)).fetchone()
    if existing:
        raise DomainError("A renewal proposal already exists for this policy.", 409, "renewal_exists")
    previous_end = date.fromisoformat(policy["end_date"])
    start = previous_end + timedelta(days=1)
    end = start + timedelta(days=364)
    proposal_id = new_id("prop")
    created = now_utc()
    connection.execute(
        "INSERT INTO proposals(id,customer_id,product_id,broker_id,state,start_date,end_date,insured_value,"
        "deductible,risk_score,created_by,created_at,updated_at,renewed_from) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (proposal_id, policy["customer_id"], policy["product_id"], policy["broker_id"], "DRAFT",
         start.isoformat(), end.isoformat(), policy["insured_value"], policy["deductible"],
         policy["risk_score"], principal.subject, created, created, policy_id),
    )
    connection.execute(
        "INSERT INTO proposal_coverages(proposal_id,coverage_id,selected_limit) "
        "SELECT ?,coverage_id,selected_limit FROM proposal_coverages WHERE proposal_id=?",
        (proposal_id, policy["proposal_id"]),
    )
    record_audit(connection, principal, "policy.renewal_started", "policy", policy_id,
                 {"renewal_proposal_id": proposal_id, "rule_version": "evaluated-on-renewal-quote"})
    return {"proposal_id": proposal_id, "renewed_from": policy_id,
            "state": "DRAFT", "start_date": start.isoformat(), "end_date": end.isoformat()}


def cancel_policy(connection: Any, principal: Principal, policy_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    policy = _owned_policy(connection, principal, policy_id)
    if policy["state"] != PolicyState.ACTIVE.value:
        raise DomainError("Only active policies can be cancelled.", 409, "invalid_state")
    reason = required_text(payload, "reason", "Cancellation reason", 300)
    effective_text = payload.get("effective_date", date.today().isoformat())
    try:
        effective = date.fromisoformat(str(effective_text))
    except ValueError as exc:
        raise DomainError("Effective date must use YYYY-MM-DD.", 422, "validation_error") from exc
    start = date.fromisoformat(policy["start_date"])
    end = date.fromisoformat(policy["end_date"])
    if effective < start or effective > end:
        raise DomainError("Effective date must fall within the policy period.", 422, "validation_error")
    total = max(1, (end - start).days)
    remaining = max(0, (end - effective).days)
    refund = round(float(policy["premium"]) * remaining / total, 2)
    changed = now_utc()
    connection.execute("UPDATE policies SET state='CANCELLED',updated_at=? WHERE id=?", (changed, policy_id))
    connection.execute(
        "UPDATE installments SET state='VOID' WHERE invoice_id IN (SELECT id FROM invoices WHERE policy_id=?) AND state='OPEN'",
        (policy_id,),
    )
    connection.execute("UPDATE invoices SET state='CANCELLED' WHERE policy_id=? AND state='OPEN'", (policy_id,))
    payment = None
    if refund > 0:
        reference = new_id("refund-sim")
        connection.execute(
            "INSERT INTO payment_simulations(id,policy_id,direction,amount,reference,status,created_at) "
            "VALUES(?,?,'CANCELLATION_REFUND',?,?,'SIMULATED',?)",
            (new_id("psim"), policy_id, refund, reference, changed),
        )
        payment = {"amount": refund, "status": "SIMULATED", "reference": reference}
    record_audit(connection, principal, "policy.cancelled", "policy", policy_id,
                 {"reason": reason, "effective_date": effective.isoformat(), "refund": refund})
    return {"policy_id": policy_id, "state": "CANCELLED", "effective_date": effective.isoformat(),
            "reason": reason, "simulated_refund": payment}


def _owned_policy(connection: Any, principal: Principal, policy_id: str) -> dict[str, Any]:
    policy = row_dict(connection.execute(
        "SELECT p.*,q.broker_id,q.insured_value,q.deductible,q.risk_score FROM policies p "
        "JOIN proposals q ON q.id=p.proposal_id WHERE p.id=?",
        (policy_id,),
    ).fetchone())
    if policy is None or (principal.role == "broker" and policy["broker_id"] != principal.subject):
        raise DomainError("Policy was not found.", 404, "not_found")
    return policy


def _allocate_reinsurance(connection: Any, policy_id: str, premium: float,
                          insured_value: float) -> dict[str, Any] | None:
    treaty = row_dict(connection.execute(
        "SELECT * FROM reinsurance_treaties WHERE active=1 ORDER BY name LIMIT 1"
    ).fetchone())
    if treaty is None:
        return None
    attachment = float(treaty["attachment"])
    limit_amount = float(treaty["limit_amount"])
    if treaty["treaty_type"] == "quota_share":
        protected_exposure = min(insured_value, limit_amount)
    else:
        protected_exposure = min(max(insured_value - attachment, 0.0), limit_amount)
    protected_fraction = protected_exposure / insured_value if insured_value else 0.0
    ceded = round(premium * protected_fraction * float(treaty["share"]), 2)
    connection.execute(
        "INSERT INTO reinsurance_allocations(id,policy_id,treaty_id,ceded_premium,retained_premium,created_at) "
        "VALUES(?,?,?,?,?,?)",
        (new_id("ri"), policy_id, treaty["id"], ceded, round(premium - ceded, 2), now_utc()),
    )
    return {"treaty": treaty["name"], "ceded_premium": ceded, "retained_premium": round(premium - ceded, 2)}
