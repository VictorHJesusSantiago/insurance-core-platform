"""Adjuster work queues, reserves, reinsurance, fraud review, and service cases."""

from __future__ import annotations

from datetime import date
from typing import Any

from .models import DomainError, Principal, TaskState, row_dict, rows_dict
from .util import new_id, now_utc, record_audit
from .validation import bounded_number, optional_text, required_text


def list_tasks(connection: Any, state: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
    if state:
        return rows_dict(connection.execute(
            "SELECT t.*,c.claim_number FROM adjuster_tasks t JOIN claims c ON c.id=t.claim_id "
            "WHERE t.state=? ORDER BY t.due_date,t.created_at LIMIT ?", (state, limit),
        ))
    return rows_dict(connection.execute(
        "SELECT t.*,c.claim_number FROM adjuster_tasks t JOIN claims c ON c.id=t.claim_id "
        "ORDER BY CASE t.state WHEN 'OPEN' THEN 0 WHEN 'IN_PROGRESS' THEN 1 ELSE 2 END,t.due_date LIMIT ?",
        (limit,),
    ))


def update_task(connection: Any, principal: Principal, task_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    task = row_dict(connection.execute("SELECT * FROM adjuster_tasks WHERE id=?", (task_id,)).fetchone())
    if task is None:
        raise DomainError("Adjuster task was not found.", 404, "not_found")
    state = payload.get("state", task["state"])
    if state not in {item.value for item in TaskState}:
        raise DomainError("Task state is not supported.", 422, "validation_error")
    transitions = {
        "OPEN": {"OPEN", "IN_PROGRESS", "CANCELLED"},
        "IN_PROGRESS": {"IN_PROGRESS", "COMPLETED", "CANCELLED"},
        "COMPLETED": {"COMPLETED"}, "CANCELLED": {"CANCELLED"},
    }
    if state not in transitions[task["state"]]:
        raise DomainError("Task cannot move to the requested state.", 409, "invalid_state_transition")
    assigned = payload.get("assigned_to", task["assigned_to"])
    if assigned is not None:
        assigned = required_text({"value": assigned}, "value", "Assignee", 80)
    notes = optional_text(payload, "notes", "Task notes", 800) if "notes" in payload else task["notes"]
    connection.execute("UPDATE adjuster_tasks SET assigned_to=?,state=?,notes=?,updated_at=? WHERE id=?",
                       (assigned, state, notes, now_utc(), task_id))
    record_audit(connection, principal, "adjuster_task.updated", "adjuster_task", task_id,
                 {"state": state, "assigned_to": assigned})
    return row_dict(connection.execute("SELECT * FROM adjuster_tasks WHERE id=?", (task_id,)).fetchone()) or {}


def add_reserve(connection: Any, principal: Principal, claim_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    if connection.execute("SELECT id FROM claims WHERE id=?", (claim_id,)).fetchone() is None:
        raise DomainError("Claim was not found.", 404, "not_found")
    amount = bounded_number(payload, "amount", "Reserve adjustment", -10_000_000, 10_000_000)
    if amount == 0:
        raise DomainError("Reserve adjustment cannot be zero.", 422, "validation_error")
    reason = required_text(payload, "reason", "Reserve rationale", 300)
    reserve_id = new_id("res")
    connection.execute("INSERT INTO reserves(id,claim_id,amount,reason,created_by,created_at) VALUES(?,?,?,?,?,?)",
                       (reserve_id, claim_id, amount, reason, principal.subject, now_utc()))
    total = float(connection.execute("SELECT SUM(amount) FROM reserves WHERE claim_id=?", (claim_id,)).fetchone()[0] or 0)
    if total < -0.01:
        raise DomainError("Reserve total cannot fall below zero.", 409, "negative_reserve")
    record_audit(connection, principal, "claim.reserve_adjusted", "claim", claim_id,
                 {"reserve_id": reserve_id, "amount": amount, "reason": reason, "total_reserve": total})
    return {"id": reserve_id, "claim_id": claim_id, "adjustment": amount, "total_reserve": total}


def list_fraud_signals(connection: Any, limit: int = 200) -> list[dict[str, Any]]:
    return rows_dict(connection.execute(
        "SELECT f.*,c.claim_number,c.state AS claim_state FROM fraud_signals f "
        "JOIN claims c ON c.id=f.claim_id ORDER BY f.created_at DESC LIMIT ?", (limit,),
    ))


def list_treaties(connection: Any) -> list[dict[str, Any]]:
    treaties = rows_dict(connection.execute("SELECT * FROM reinsurance_treaties ORDER BY name"))
    for treaty in treaties:
        treaty["allocations"] = rows_dict(connection.execute(
            "SELECT a.id,a.policy_id,p.policy_number,a.ceded_premium,a.retained_premium,a.created_at "
            "FROM reinsurance_allocations a JOIN policies p ON p.id=a.policy_id WHERE a.treaty_id=? "
            "ORDER BY a.created_at DESC LIMIT 25", (treaty["id"],),
        ))
    return treaties


def create_treaty(connection: Any, principal: Principal, payload: dict[str, Any]) -> dict[str, Any]:
    treaty_id = required_text(payload, "id", "Treaty code", 40).lower()
    name = required_text(payload, "name", "Treaty name", 120)
    treaty_type = required_text(payload, "treaty_type", "Treaty type", 40).lower()
    if treaty_type not in {"quota_share", "surplus", "excess_of_loss"}:
        raise DomainError("Treaty type must be quota_share, surplus, or excess_of_loss.", 422, "validation_error")
    attachment = bounded_number(payload, "attachment", "Attachment point", 0, 100_000_000)
    limit_amount = bounded_number(payload, "limit_amount", "Treaty limit", 1, 250_000_000)
    share = bounded_number(payload, "share", "Ceded share", 0.01, 0.95)
    connection.execute(
        "INSERT INTO reinsurance_treaties(id,name,treaty_type,attachment,limit_amount,share,active) VALUES(?,?,?,?,?,?,1)",
        (treaty_id, name, treaty_type, attachment, limit_amount, share),
    )
    record_audit(connection, principal, "reinsurance_treaty.created", "reinsurance_treaty", treaty_id,
                 {"treaty_type": treaty_type, "attachment": attachment, "limit_amount": limit_amount, "share": share})
    return {"id": treaty_id, "name": name, "treaty_type": treaty_type, "attachment": attachment,
            "limit_amount": limit_amount, "share": share, "active": True}


def create_service_case(connection: Any, principal: Principal, payload: dict[str, Any]) -> dict[str, Any]:
    customer_id = required_text(payload, "customer_id", "Customer", 48)
    customer = connection.execute("SELECT id FROM customers WHERE id=?", (customer_id,)).fetchone()
    if customer is None:
        raise DomainError("Customer was not found.", 404, "not_found")
    policy_id = payload.get("policy_id")
    if principal.role == "broker" and not policy_id:
        raise DomainError("Broker service cases must be linked to one of that broker's policies.",
                          422, "policy_required")
    if policy_id and connection.execute("SELECT id FROM policies WHERE id=? AND customer_id=?", (policy_id, customer_id)).fetchone() is None:
        raise DomainError("Policy does not belong to this customer.", 422, "invalid_policy")
    if principal.role == "broker" and policy_id:
        owner = connection.execute(
            "SELECT q.broker_id FROM policies p JOIN proposals q ON q.id=p.proposal_id WHERE p.id=?",
            (policy_id,),
        ).fetchone()
        if owner is None or owner["broker_id"] != principal.subject:
            raise DomainError("Policy was not found.", 404, "not_found")
    subject = required_text(payload, "subject", "Case subject", 120)
    category = required_text(payload, "category", "Case category", 40).lower()
    description = required_text(payload, "description", "Case description", 1000)
    priority = payload.get("priority", "NORMAL")
    if priority not in {"LOW", "NORMAL", "HIGH", "URGENT"}:
        raise DomainError("Case priority is not supported.", 422, "validation_error")
    case_id = new_id("case")
    created = now_utc()
    connection.execute(
        "INSERT INTO service_cases(id,customer_id,policy_id,subject,category,status,priority,description,owner,created_at,updated_at) "
        "VALUES(?,?,?,?,?,'OPEN',?,?,?,?,?)",
        (case_id, customer_id, policy_id, subject, category, priority, description, principal.subject, created, created),
    )
    record_audit(connection, principal, "service_case.created", "service_case", case_id,
                 {"category": category, "priority": priority})
    return {"id": case_id, "customer_id": customer_id, "policy_id": policy_id,
            "subject": subject, "category": category, "status": "OPEN", "priority": priority}


def list_service_cases(connection: Any, principal: Principal, limit: int = 100) -> list[dict[str, Any]]:
    query = (
        "SELECT s.id,s.customer_id,c.display_name AS customer_name,s.policy_id,s.subject,s.category,"
        "s.status,s.priority,s.owner,s.created_at,s.updated_at FROM service_cases s "
        "JOIN customers c ON c.id=s.customer_id "
    )
    params: tuple[Any, ...] = (limit,)
    if principal.role == "broker":
        query = (
            "SELECT s.id,s.customer_id,c.display_name AS customer_name,s.policy_id,s.subject,s.category,"
            "s.status,s.priority,s.owner,s.created_at,s.updated_at FROM service_cases s "
            "JOIN customers c ON c.id=s.customer_id JOIN policies p ON p.id=s.policy_id "
            "JOIN proposals q ON q.id=p.proposal_id "
            "WHERE q.broker_id=? ORDER BY s.updated_at DESC LIMIT ?"
        )
        params = (principal.subject, limit)
    else:
        query += "ORDER BY s.updated_at DESC LIMIT ?"
    return rows_dict(connection.execute(query, params))


def update_service_case(connection: Any, principal: Principal, case_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    case = row_dict(connection.execute("SELECT * FROM service_cases WHERE id=?", (case_id,)).fetchone())
    if case is None:
        raise DomainError("Service case was not found.", 404, "not_found")
    if principal.role == "broker" and case["policy_id"]:
        ownership = connection.execute(
            "SELECT q.broker_id FROM policies p JOIN proposals q ON q.id=p.proposal_id WHERE p.id=?",
            (case["policy_id"],),
        ).fetchone()
        if ownership is None or ownership["broker_id"] != principal.subject:
            raise DomainError("Service case was not found.", 404, "not_found")
    status = payload.get("status", case["status"])
    allowed = {"OPEN": {"OPEN", "IN_PROGRESS", "RESOLVED"},
               "IN_PROGRESS": {"IN_PROGRESS", "RESOLVED", "OPEN"},
               "RESOLVED": {"RESOLVED"}}
    if status not in allowed.get(case["status"], set()):
        raise DomainError("Service case cannot move to that status.", 409, "invalid_state_transition")
    owner = payload.get("owner", case["owner"])
    if owner is not None:
        owner = required_text({"owner": owner}, "owner", "Case owner", 80)
    connection.execute("UPDATE service_cases SET status=?,owner=?,updated_at=? WHERE id=?",
                       (status, owner, now_utc(), case_id))
    record_audit(connection, principal, "service_case.updated", "service_case", case_id,
                 {"status": status, "owner": owner})
    return row_dict(connection.execute("SELECT * FROM service_cases WHERE id=?", (case_id,)).fetchone()) or {}


def due_task_summary(connection: Any) -> dict[str, int]:
    today = date.today().isoformat()
    totals = connection.execute(
        "SELECT COUNT(*) AS all_tasks,SUM(CASE WHEN due_date<? AND state IN ('OPEN','IN_PROGRESS') "
        "THEN 1 ELSE 0 END) AS overdue FROM adjuster_tasks", (today,),
    ).fetchone()
    return {"open": int(totals["all_tasks"] or 0), "overdue": int(totals["overdue"] or 0)}
