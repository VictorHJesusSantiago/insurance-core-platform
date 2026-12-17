"""Installment schedules and explicitly simulated payment operations."""

from __future__ import annotations

import calendar
from datetime import date
from typing import Any

from .models import DomainError, Principal, row_dict, rows_dict
from .util import cents, new_id, now_utc, record_audit


def create_invoice_schedule(connection: Any, policy_id: str, premium: float, start_date: str, count: int = 4) -> dict[str, Any]:
    if count < 1 or count > 12:
        raise DomainError("Installment count must be from 1 to 12.", 422, "validation_error")
    invoice_id = new_id("inv")
    connection.execute("INSERT INTO invoices(id,policy_id,total,state,created_at) VALUES(?,?,?,'OPEN',?)",
                       (invoice_id, policy_id, premium, now_utc()))
    total_cents = cents(premium)
    base, remainder = divmod(total_cents, count)
    start = date.fromisoformat(start_date)
    made = []
    for position in range(count):
        amount = (base + (1 if position < remainder else 0)) / 100
        due = _add_months(start, position).isoformat()
        installment_id = new_id("inst")
        connection.execute(
            "INSERT INTO installments(id,invoice_id,sequence,amount,due_date,state) VALUES(?,?,?,?,?,'OPEN')",
            (installment_id, invoice_id, position + 1, amount, due),
        )
        made.append({"id": installment_id, "sequence": position + 1, "amount": amount, "due_date": due, "state": "OPEN"})
    return {"id": invoice_id, "total": premium, "state": "OPEN", "installments": made}


def list_invoices(connection: Any, principal: Principal, limit: int = 100) -> list[dict[str, Any]]:
    sql = (
        "SELECT i.id,i.policy_id,p.policy_number,i.total,i.state,i.created_at "
        "FROM invoices i JOIN policies p ON p.id=i.policy_id "
        "ORDER BY i.created_at DESC LIMIT ?"
    )
    params: tuple[Any, ...] = (limit,)
    if principal.role == "broker":
        sql = (
            "SELECT i.id,i.policy_id,p.policy_number,i.total,i.state,i.created_at "
            "FROM invoices i JOIN policies p ON p.id=i.policy_id JOIN proposals q ON q.id=p.proposal_id "
            "WHERE q.broker_id=? ORDER BY i.created_at DESC LIMIT ?"
        )
        params = (principal.subject, limit)
    invoices = rows_dict(connection.execute(sql, params))
    for invoice in invoices:
        invoice["installments"] = rows_dict(connection.execute(
            "SELECT id,sequence,amount,due_date,state,paid_at,payment_reference FROM installments "
            "WHERE invoice_id=? ORDER BY sequence", (invoice["id"],),
        ))
    return invoices


def get_invoice(connection: Any, principal: Principal, invoice_id: str) -> dict[str, Any]:
    query = (
        "SELECT i.id,i.policy_id,p.policy_number,p.customer_id,i.total,i.state,i.created_at,q.broker_id "
        "FROM invoices i JOIN policies p ON p.id=i.policy_id JOIN proposals q ON q.id=p.proposal_id "
        "WHERE i.id=?"
    )
    invoice = row_dict(connection.execute(query, (invoice_id,)).fetchone())
    if invoice is None or (principal.role == "broker" and invoice["broker_id"] != principal.subject):
        raise DomainError("Invoice was not found.", 404, "not_found")
    invoice["installments"] = rows_dict(connection.execute(
        "SELECT id,sequence,amount,due_date,state,paid_at,payment_reference FROM installments "
        "WHERE invoice_id=? ORDER BY sequence", (invoice_id,),
    ))
    invoice["outstanding_balance"] = round(sum(
        float(item["amount"]) for item in invoice["installments"] if item["state"] == "OPEN"
    ), 2)
    invoice["payment_mode"] = "local-simulator-only"
    return invoice


def simulate_installment_payment(connection: Any, principal: Principal, installment_id: str) -> dict[str, Any]:
    row = connection.execute(
        "SELECT n.*,i.policy_id,p.proposal_id,q.broker_id FROM installments n "
        "JOIN invoices i ON i.id=n.invoice_id JOIN policies p ON p.id=i.policy_id "
        "JOIN proposals q ON q.id=p.proposal_id WHERE n.id=?", (installment_id,),
    ).fetchone()
    installment = row_dict(row)
    if installment is None:
        raise DomainError("Installment was not found.", 404, "not_found")
    if principal.role == "broker" and installment["broker_id"] != principal.subject:
        raise DomainError("Installment was not found.", 404, "not_found")
    if installment["state"] != "OPEN":
        raise DomainError("Only open installments can be paid.", 409, "invalid_state")
    reference = new_id("pay-sim")
    paid = now_utc()
    connection.execute(
        "UPDATE installments SET state='PAID',paid_at=?,payment_reference=? WHERE id=? AND state='OPEN'",
        (paid, reference, installment_id),
    )
    connection.execute(
        "INSERT INTO payment_simulations(id,installment_id,direction,amount,reference,status,created_at) "
        "VALUES(?,?,'PREMIUM_COLLECTION',?,?,'SIMULATED',?)",
        (new_id("psim"), installment_id, installment["amount"], reference, paid),
    )
    connection.execute(
        "UPDATE invoices SET state=CASE WHEN NOT EXISTS "
        "(SELECT 1 FROM installments WHERE invoice_id=? AND state='OPEN') THEN 'PAID' ELSE 'OPEN' END WHERE id=?",
        (installment["invoice_id"], installment["invoice_id"]),
    )
    record_audit(connection, principal, "billing.payment_simulated", "installment", installment_id,
                 {"amount": installment["amount"], "reference": reference, "provider": "local-simulator"})
    return {"installment_id": installment_id, "amount": installment["amount"],
            "state": "PAID", "payment_status": "SIMULATED", "reference": reference}


def _add_months(value: date, offset: int) -> date:
    month_number = value.month - 1 + offset
    year = value.year + month_number // 12
    month = month_number % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)
