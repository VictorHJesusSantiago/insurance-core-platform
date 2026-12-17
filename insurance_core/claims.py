"""Claims intake, review, decision, reserve, fraud, and simulated settlement."""

from __future__ import annotations

import json
from datetime import date
from typing import Any

from .models import ClaimState, DomainError, Principal, row_dict, rows_dict, transition
from .util import load_json, new_id, now_utc, record_audit
from .validation import bounded_number, optional_text, required_text

CLAIMS_RULE_VERSION = "demo-claims-2026.1"


def report_claim(connection: Any, principal: Principal, payload: dict[str, Any]) -> dict[str, Any]:
    policy_id = required_text(payload, "policy_id", "Policy", 48)
    policy = row_dict(connection.execute(
        "SELECT p.*,q.broker_id,q.insured_value FROM policies p "
        "JOIN proposals q ON q.id=p.proposal_id WHERE p.id=?",
        (policy_id,),
    ).fetchone())
    if policy is None or (principal.role == "broker" and policy["broker_id"] != principal.subject):
        raise DomainError("An eligible policy is required.", 404, "not_found")
    if policy["state"] not in {"ACTIVE", "EXPIRED"}:
        raise DomainError("Claims require an active or expired policy.", 409, "policy_not_eligible")
    try:
        loss_date = date.fromisoformat(str(payload.get("loss_date"))).isoformat()
    except ValueError as exc:
        raise DomainError("Loss date must use YYYY-MM-DD.", 422, "validation_error") from exc
    if loss_date < policy["start_date"] or loss_date > policy["end_date"]:
        raise DomainError("Loss date must fall within the policy coverage period.", 422, "loss_outside_coverage")
    amount = bounded_number(payload, "reported_amount", "Reported loss amount", 1, float(policy["insured_value"]))
    description = required_text(payload, "description", "Loss description", 1000)
    claim_id = new_id("clm")
    claim_number = "CLM-" + claim_id.split("_", 1)[1].upper()
    created = now_utc()
    empty = {"rule_version": CLAIMS_RULE_VERSION, "factors": [], "analysis": "Pending review"}
    connection.execute(
        "INSERT INTO claims(id,claim_number,policy_id,customer_id,state,loss_date,reported_amount,approved_amount,"
        "description,analysis_json,rule_version,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (claim_id, claim_number, policy_id, policy["customer_id"], ClaimState.REPORTED.value, loss_date,
         amount, None, description, json.dumps(empty), CLAIMS_RULE_VERSION, created, created),
    )
    task_id = new_id("task")
    connection.execute(
        "INSERT INTO adjuster_tasks(id,claim_id,title,assigned_to,priority,state,due_date,notes,created_at,updated_at) "
        "VALUES(?,?,?,?,'NORMAL','OPEN',?,'Initial claim review',?,?)",
        (task_id, claim_id, "Review new claim", None, date.today().isoformat(), created, created),
    )
    connection.execute(
        "INSERT INTO reserves(id,claim_id,amount,reason,created_by,created_at) VALUES(?,?,?,?,?,?)",
        (new_id("res"), claim_id, amount, "Initial reported loss estimate", principal.subject, created),
    )
    record_audit(connection, principal, "claim.reported", "claim", claim_id,
                 {"policy_id": policy_id, "reported_amount": amount, "rule_version": CLAIMS_RULE_VERSION})
    return get_claim(connection, principal, claim_id)


def analyze_claim(connection: Any, principal: Principal, claim_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    claim = _get_claim_record(connection, principal, claim_id)
    current = ClaimState(claim["state"])
    next_state = transition(current, ClaimState.UNDER_REVIEW, {
        ClaimState.REPORTED: {ClaimState.UNDER_REVIEW},
        ClaimState.NEEDS_INFORMATION: {ClaimState.UNDER_REVIEW},
    })
    policy = row_dict(connection.execute("SELECT * FROM policies WHERE id=?", (claim["policy_id"],)).fetchone()) or {}
    notes = optional_text(payload, "notes", "Analysis notes", 800)
    factors = [
        {"code": "coverage_window", "result": "pass", "explanation": "Reported loss is inside the recorded coverage dates."},
        {"code": "reported_amount", "result": "review", "explanation": "Amount is compared with the policy deductible and insured value; a human makes the decision.",
         "observed": claim["reported_amount"], "insured_value": policy.get("insured_value")},
    ]
    signal_inputs = []
    days_to_report = (date.fromisoformat(claim["created_at"][:10]) - date.fromisoformat(claim["loss_date"])).days
    if days_to_report > 30:
        signal_inputs.append(("LATE_NOTICE", "LOW", "Notice was submitted more than 30 days after the loss date.", 15))
    amount = float(claim["reported_amount"])
    if abs(amount - round(amount / 1000) * 1000) < 0.01 and amount >= 5000:
        signal_inputs.append(("ROUND_AMOUNT", "LOW", "Reported amount is an exact round thousand; review as a non-decisional signal.", 8))
    for code, severity, explanation, score in signal_inputs:
        connection.execute(
            "INSERT OR IGNORE INTO fraud_signals(id,claim_id,signal_code,severity,explanation,score,created_at) "
            "VALUES(?,?,?,?,?,?,?)",
            (new_id("fraud"), claim_id, code, severity, explanation, score, now_utc()),
        )
    fraud = rows_dict(connection.execute(
        "SELECT signal_code,severity,explanation,score FROM fraud_signals WHERE claim_id=? ORDER BY signal_code",
        (claim_id,),
    ))
    factors.append({"code": "fraud_indicators", "result": "human_review_only", "signals": fraud,
                    "explanation": "Signals do not determine eligibility or deny the claim."})
    analysis = {"rule_version": CLAIMS_RULE_VERSION, "factors": factors, "notes": notes,
                "analyzed_by": principal.subject, "analyzed_at": now_utc(), "manual_decision_required": True}
    connection.execute("UPDATE claims SET state=?,analysis_json=?,updated_at=? WHERE id=?",
                       (next_state, json.dumps(analysis, ensure_ascii=False), now_utc(), claim_id))
    record_audit(connection, principal, "claim.analyzed", "claim", claim_id,
                 {"rule_version": CLAIMS_RULE_VERSION, "factor_codes": [item["code"] for item in factors]})
    return get_claim(connection, principal, claim_id)


def decide_claim(connection: Any, principal: Principal, claim_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    claim = _get_claim_record(connection, principal, claim_id)
    if claim["state"] != ClaimState.UNDER_REVIEW.value:
        raise DomainError("A claim must be under review before a decision.", 409, "invalid_state")
    decision = payload.get("decision")
    if decision not in {ClaimState.APPROVED.value, ClaimState.DENIED.value, ClaimState.NEEDS_INFORMATION.value}:
        raise DomainError("Decision must be APPROVED, DENIED, or NEEDS_INFORMATION.", 422, "validation_error")
    rationale = required_text(payload, "rationale", "Decision rationale", 500)
    current = ClaimState(claim["state"])
    target = ClaimState(decision)
    next_state = transition(current, target, {
        ClaimState.UNDER_REVIEW: {ClaimState.NEEDS_INFORMATION, ClaimState.APPROVED, ClaimState.DENIED}
    })
    approved_amount = None
    if target == ClaimState.APPROVED:
        approved_amount = bounded_number(payload, "approved_amount", "Approved amount", 0.01,
                                         float(claim["reported_amount"]))
    details = load_json(claim["analysis_json"], {})
    details["decision"] = {"state": decision, "rationale": rationale, "by": principal.subject,
                           "at": now_utc(), "rule_version": CLAIMS_RULE_VERSION}
    connection.execute(
        "UPDATE claims SET state=?,approved_amount=?,analysis_json=?,updated_at=? WHERE id=?",
        (next_state, approved_amount, __import__("json").dumps(details, ensure_ascii=False), now_utc(), claim_id),
    )
    prior_reserve = float(connection.execute(
        "SELECT COALESCE(SUM(amount),0) FROM reserves WHERE claim_id=?", (claim_id,)
    ).fetchone()[0])
    target_reserve = approved_amount or 0.0
    reserve_delta = round(target_reserve - prior_reserve, 2)
    if abs(reserve_delta) >= 0.01:
        connection.execute(
            "INSERT INTO reserves(id,claim_id,amount,reason,created_by,created_at) VALUES(?,?,?,?,?,?)",
            (new_id("res"), claim_id, reserve_delta,
             "Decision reserve adjustment, positive adds and negative releases", principal.subject, now_utc()),
        )
    record_audit(connection, principal, "claim.decided", "claim", claim_id,
                 {"decision": decision, "rationale": rationale, "approved_amount": approved_amount,
                  "rule_version": CLAIMS_RULE_VERSION})
    return get_claim(connection, principal, claim_id)


def simulate_claim_payment(connection: Any, principal: Principal, claim_id: str) -> dict[str, Any]:
    claim = _get_claim_record(connection, principal, claim_id)
    if claim["state"] != ClaimState.APPROVED.value or not claim["approved_amount"]:
        raise DomainError("Only approved claims with a positive amount can be paid.", 409, "claim_not_approved")
    reference = new_id("claim-pay-sim")
    created = now_utc()
    payment_id = new_id("psim")
    connection.execute(
        "INSERT INTO payment_simulations(id,claim_id,direction,amount,reference,status,created_at) "
        "VALUES(?,?,'CLAIM_INDEMNITY',?,?,'SIMULATED',?)",
        (payment_id, claim_id, claim["approved_amount"], reference, created),
    )
    connection.execute("UPDATE claims SET state='PAYMENT_SIMULATED',updated_at=? WHERE id=?", (created, claim_id))
    record_audit(connection, principal, "claim.payment_simulated", "claim", claim_id,
                 {"amount": claim["approved_amount"], "reference": reference, "provider": "local-simulator"})
    return {"claim_id": claim_id, "amount": claim["approved_amount"], "status": "SIMULATED",
            "reference": reference, "state": ClaimState.PAYMENT_SIMULATED.value}


def close_claim(connection: Any, principal: Principal, claim_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    claim = _get_claim_record(connection, principal, claim_id)
    reason = required_text(payload, "closure_note", "Closure note", 400)
    current = ClaimState(claim["state"])
    next_state = transition(current, ClaimState.CLOSED, {
        ClaimState.DENIED: {ClaimState.CLOSED}, ClaimState.PAYMENT_SIMULATED: {ClaimState.CLOSED}
    })
    details = load_json(claim["analysis_json"], {})
    details["closure"] = {"note": reason, "by": principal.subject, "at": now_utc()}
    connection.execute("UPDATE claims SET state=?,analysis_json=?,updated_at=? WHERE id=?",
                       (next_state, json.dumps(details, ensure_ascii=False), now_utc(), claim_id))
    connection.execute("UPDATE adjuster_tasks SET state='COMPLETED',updated_at=? WHERE claim_id=? AND state!='CANCELLED'",
                       (now_utc(), claim_id))
    record_audit(connection, principal, "claim.closed", "claim", claim_id, {"closure_note": reason})
    return get_claim(connection, principal, claim_id)


def get_claim(connection: Any, principal: Principal, claim_id: str) -> dict[str, Any]:
    claim = _get_claim_record(connection, principal, claim_id)
    claim["analysis"] = load_json(claim.pop("analysis_json"), {})
    claim["documents"] = rows_dict(connection.execute(
        "SELECT id,name,media_type,byte_size,classification,uploaded_by,created_at FROM documents WHERE claim_id=? ORDER BY created_at",
        (claim_id,),
    ))
    claim["tasks"] = rows_dict(connection.execute(
        "SELECT id,title,assigned_to,priority,state,due_date,notes FROM adjuster_tasks WHERE claim_id=? ORDER BY created_at",
        (claim_id,),
    ))
    claim["reserves"] = rows_dict(connection.execute(
        "SELECT id,amount,reason,created_by,created_at FROM reserves WHERE claim_id=? ORDER BY created_at",
        (claim_id,),
    ))
    claim["fraud_signals"] = rows_dict(connection.execute(
        "SELECT signal_code,severity,explanation,score,created_at FROM fraud_signals WHERE claim_id=? ORDER BY created_at",
        (claim_id,),
    ))
    claim["payments"] = rows_dict(connection.execute(
        "SELECT direction,amount,reference,status,created_at FROM payment_simulations WHERE claim_id=? ORDER BY created_at",
        (claim_id,),
    ))
    return claim


def list_claims(connection: Any, principal: Principal, limit: int = 100) -> list[dict[str, Any]]:
    query = (
        "SELECT c.id,c.claim_number,c.policy_id,c.state,c.loss_date,c.reported_amount,c.approved_amount,"
        "c.created_at,cu.display_name AS customer_name,p.policy_number "
        "FROM claims c JOIN customers cu ON cu.id=c.customer_id JOIN policies p ON p.id=c.policy_id "
    )
    params: tuple[Any, ...] = (limit,)
    if principal.role == "broker":
        query += "JOIN proposals q ON q.id=p.proposal_id WHERE q.broker_id=? "
        params = (principal.subject, limit)
    query += "ORDER BY c.updated_at DESC LIMIT ?"
    return rows_dict(connection.execute(query, params))


def _get_claim_record(connection: Any, principal: Principal, claim_id: str) -> dict[str, Any]:
    claim = row_dict(connection.execute(
        "SELECT c.*,q.broker_id,cu.display_name AS customer_name FROM claims c "
        "JOIN policies p ON p.id=c.policy_id JOIN proposals q ON q.id=p.proposal_id "
        "JOIN customers cu ON cu.id=c.customer_id WHERE c.id=?", (claim_id,),
    ).fetchone())
    if claim is None or (principal.role == "broker" and claim["broker_id"] != principal.subject):
        raise DomainError("Claim was not found.", 404, "not_found")
    return claim
