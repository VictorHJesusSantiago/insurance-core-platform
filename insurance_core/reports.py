"""Aggregate actuarial and operational views over synthetic portfolio data."""

from __future__ import annotations

from typing import Any

from .access import broker_filter
from .models import rows_dict
from .operations import due_task_summary

REPORTS_RULE_NOTE = (
    "Illustrative management information over local synthetic data. It is not an actuarial opinion, "
    "reserve certification, pricing recommendation, or financial advice."
)


def overview(connection: Any, principal: Any) -> dict[str, Any]:
    policy_where, policy_params = broker_filter(principal, "q")
    policy_counts = rows_dict(connection.execute(
        "SELECT p.state,COUNT(*) AS count,ROUND(SUM(p.premium),2) AS written_premium "
        "FROM policies p JOIN proposals q ON q.id=p.proposal_id "
        f"WHERE {policy_where} GROUP BY p.state ORDER BY p.state", policy_params,
    ))
    claim_query = (
        "SELECT c.state,COUNT(*) AS count,ROUND(SUM(c.reported_amount),2) AS reported_loss "
        "FROM claims c JOIN policies p ON p.id=c.policy_id JOIN proposals q ON q.id=p.proposal_id "
    )
    claim_params: tuple[Any, ...] = ()
    if principal.role == "broker":
        claim_query += "WHERE q.broker_id=? "
        claim_params = (principal.subject,)
    claim_query += "GROUP BY c.state ORDER BY c.state"
    claims = rows_dict(connection.execute(claim_query, claim_params))
    proposals = connection.execute(
        "SELECT COUNT(*) FROM proposals p JOIN broker_channels b ON b.id=p.broker_id "
        "WHERE p.broker_id=?", (principal.subject,),
    ).fetchone()[0] if principal.role == "broker" else connection.execute("SELECT COUNT(*) FROM proposals").fetchone()[0]
    open_tasks = due_task_summary(connection) if principal.role in {"operator", "adjuster"} else {"open": 0, "overdue": 0}
    return {
        "proposals": int(proposals),
        "policies_by_state": policy_counts,
        "claims_by_state": claims,
        "adjuster_tasks": open_tasks,
        "currency": "USD",
        "data_classification": "synthetic-demo",
        "notice": REPORTS_RULE_NOTE,
    }


def actuarial_summary(connection: Any, principal: Any) -> dict[str, Any]:
    policy_where, policy_params = broker_filter(principal, "q")
    scope = "WHERE q.broker_id=?" if principal.role == "broker" else ""
    product_params = policy_params * 3
    product_rows = rows_dict(connection.execute(
        "WITH policy_totals AS ("
        "SELECT p.product_id,COUNT(*) AS policy_count,"
        "SUM(CASE WHEN p.state IN ('ACTIVE','EXPIRED','RENEWED') THEN p.premium ELSE 0 END) AS earned_proxy,"
        "SUM(CASE WHEN p.state='ACTIVE' THEN p.premium ELSE 0 END) AS in_force_premium "
        "FROM policies p JOIN proposals q ON q.id=p.proposal_id " + scope + " GROUP BY p.product_id), "
        "claim_totals AS (SELECT p.product_id,COUNT(c.id) AS claim_count,"
        "SUM(c.reported_amount) AS reported_loss FROM policies p JOIN proposals q ON q.id=p.proposal_id "
        "LEFT JOIN claims c ON c.policy_id=p.id " + scope + " GROUP BY p.product_id), "
        "reserve_totals AS (SELECT p.product_id,SUM(r.amount) AS open_reserve FROM policies p "
        "JOIN proposals q ON q.id=p.proposal_id JOIN claims c ON c.policy_id=p.id "
        "JOIN reserves r ON r.claim_id=c.id " + scope + " GROUP BY p.product_id) "
        "SELECT pr.id AS product_id,pr.name AS product_name,COALESCE(pt.policy_count,0) AS policy_count,"
        "ROUND(COALESCE(pt.earned_proxy,0),2) AS earned_proxy,ROUND(COALESCE(pt.in_force_premium,0),2) AS in_force_premium,"
        "ROUND(COALESCE(ct.reported_loss,0),2) AS reported_loss,COALESCE(ct.claim_count,0) AS claim_count,"
        "ROUND(COALESCE(rt.open_reserve,0),2) AS open_reserve FROM products pr "
        "LEFT JOIN policy_totals pt ON pt.product_id=pr.id LEFT JOIN claim_totals ct ON ct.product_id=pr.id "
        "LEFT JOIN reserve_totals rt ON rt.product_id=pr.id ORDER BY pr.name", product_params,
    ))
    for product in product_rows:
        premium = float(product["earned_proxy"] or 0)
        losses = float(product["reported_loss"] or 0)
        product["loss_ratio_proxy"] = round(losses / premium, 4) if premium else None
        product["claim_frequency_proxy"] = round(product["claim_count"] / product["policy_count"], 4) if product["policy_count"] else 0
    monthly = rows_dict(connection.execute(
        "SELECT substr(p.issued_at,1,7) AS month,COUNT(*) AS policies,ROUND(SUM(p.premium),2) AS written_premium "
        "FROM policies p JOIN proposals q ON q.id=p.proposal_id "
        f"WHERE {policy_where} GROUP BY month ORDER BY month DESC LIMIT 18", policy_params,
    ))
    return {
        "as_of": _as_of(),
        "method": "Simple aggregates; earned premium and loss ratio are proxies without exposure recognition.",
        "products": product_rows,
        "monthly_written_premium": list(reversed(monthly)),
        "notice": REPORTS_RULE_NOTE,
    }


def billing_summary(connection: Any, principal: Any) -> dict[str, Any]:
    where = ""
    params: tuple[Any, ...] = ()
    if principal.role == "broker":
        where = "WHERE q.broker_id=?"
        params = (principal.subject,)
    row = connection.execute(
        "SELECT COUNT(*) AS count,ROUND(COALESCE(SUM(n.amount),0),2) AS open_amount "
        "FROM installments n JOIN invoices i ON i.id=n.invoice_id JOIN policies p ON p.id=i.policy_id "
        "JOIN proposals q ON q.id=p.proposal_id " + where + (" AND " if where else " WHERE ") + "n.state='OPEN'",
        params,
    ).fetchone()
    return {"open_installments": int(row["count"] or 0), "open_amount": float(row["open_amount"] or 0),
            "payment_adapter": "local-simulator-only"}


def _reserve_for_product(connection: Any, product_id: str, principal: Any) -> float:
    query = (
        "SELECT COALESCE(SUM(r.amount),0) FROM reserves r JOIN claims c ON c.id=r.claim_id "
        "JOIN policies p ON p.id=c.policy_id JOIN proposals q ON q.id=p.proposal_id WHERE p.product_id=?"
    )
    params: tuple[Any, ...] = (product_id,)
    if principal.role == "broker":
        query += " AND q.broker_id=?"
        params = (product_id, principal.subject)
    return round(float(connection.execute(query, params).fetchone()[0] or 0), 2)


def _as_of() -> str:
    from datetime import UTC, datetime
    return datetime.now(UTC).date().isoformat()
