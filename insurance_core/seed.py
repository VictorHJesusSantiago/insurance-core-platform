"""Deterministic synthetic product and starter records for the local demo."""

from __future__ import annotations

import json
from datetime import date, timedelta
from typing import Any

from .billing import create_invoice_schedule
from .pricing import calculate_premium
from .store import Database
from .underwriting import evaluate_risk
from .util import now_utc

DEMO_PRODUCT = "home-basic"
DEMO_BROKER = "broker-north"
DEMO_TREATY = "quota-share-demo"


def seed_demo(database: Database) -> dict[str, int]:
    """Insert stable sample records once; repeated calls leave user data untouched."""
    with database.transaction() as connection:
        if connection.execute("SELECT 1 FROM products WHERE id=?", (DEMO_PRODUCT,)).fetchone() is None:
            now = now_utc()
            connection.execute(
                "INSERT INTO products(id,name,line,currency,base_rate,deductible_min,rule_version,active,created_at) "
                "VALUES(?,?,?,?,?,?,?,?,?)",
                (DEMO_PRODUCT, "Home Protection Demo", "property", "USD", 0.0035, 500.0,
                 "demo-rating-2026.1", 1, now),
            )
            coverages = [
                ("home-building", "Building", 500_000.0, 0.11, 1),
                ("home-contents", "Contents", 150_000.0, 0.08, 0),
                ("home-liability", "Personal liability", 250_000.0, 0.05, 1),
            ]
            connection.executemany(
                "INSERT INTO coverages(id,product_id,name,limit_amount,rate_factor,required) VALUES(?,?,?,?,?,?)",
                [(code, DEMO_PRODUCT, name, limit_amount, factor, required)
                 for code, name, limit_amount, factor, required in coverages],
            )
        connection.execute(
            "INSERT OR IGNORE INTO broker_channels(id,name,commission_rate,active,created_at) VALUES(?,?,?,?,?)",
            (DEMO_BROKER, "Northstar Sample Brokers", 0.12, 1, now_utc()),
        )
        connection.execute(
            "INSERT OR IGNORE INTO broker_channels(id,name,commission_rate,active,created_at) VALUES(?,?,?,?,?)",
            ("broker-south", "Southern Cross Demo Brokers", 0.1, 1, now_utc()),
        )
        connection.execute(
            "INSERT OR IGNORE INTO reinsurance_treaties(id,name,treaty_type,attachment,limit_amount,share,active) "
            "VALUES(?,?,?,?,?,?,1)",
            (DEMO_TREATY, "Demo Quota Share 20%", "quota_share", 0, 2_000_000, 0.2),
        )
        if connection.execute("SELECT 1 FROM proposals WHERE id='prop_demo_draft'").fetchone() is None:
            _seed_draft(connection)
        if connection.execute("SELECT 1 FROM policies WHERE id='pol_demo_active'").fetchone() is None:
            _seed_active_policy(connection)
        _refresh_demo_quote_snapshot(connection)
    return database.table_counts()


def _seed_draft(connection: Any) -> None:
    created = now_utc()
    start = date.today() + timedelta(days=10)
    end = start + timedelta(days=364)
    connection.execute(
        "INSERT INTO customers(id,display_name,email,phone,tax_id,created_at) VALUES(?,?,?,?,?,?)",
        ("cus_demo_draft", "Samira Oliveira (synthetic)", "samira@example.test", "+1 555 010 0101",
         "SYNTH-0001", created),
    )
    connection.execute(
        "INSERT INTO proposals(id,customer_id,product_id,broker_id,state,start_date,end_date,insured_value,"
        "deductible,risk_score,created_by,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("prop_demo_draft", "cus_demo_draft", DEMO_PRODUCT, DEMO_BROKER, "DRAFT", start.isoformat(),
         end.isoformat(), 240_000, 1500, 24, "seed", created, created),
    )
    connection.executemany(
        "INSERT INTO proposal_coverages(proposal_id,coverage_id,selected_limit) VALUES(?,?,?)",
        [("prop_demo_draft", "home-building", 240_000),
         ("prop_demo_draft", "home-contents", 75_000),
         ("prop_demo_draft", "home-liability", 250_000)],
    )


def _seed_active_policy(connection: Any) -> None:
    created = now_utc()
    start = date.today() - timedelta(days=30)
    end = start + timedelta(days=365)
    connection.execute(
        "INSERT INTO customers(id,display_name,email,phone,tax_id,created_at) VALUES(?,?,?,?,?,?)",
        ("cus_demo_active", "Rui Mendes (synthetic)", "rui@example.test", "+1 555 010 0102",
         "SYNTH-0002", created),
    )
    connection.execute(
        "INSERT INTO proposals(id,customer_id,product_id,broker_id,state,start_date,end_date,insured_value,"
        "deductible,risk_score,created_by,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("prop_demo_active", "cus_demo_active", DEMO_PRODUCT, DEMO_BROKER, "ISSUED", start.isoformat(),
         end.isoformat(), 180_000, 2000, 30, "seed", created, created),
    )
    connection.executemany(
        "INSERT INTO proposal_coverages(proposal_id,coverage_id,selected_limit) VALUES(?,?,?)",
        [("prop_demo_active", "home-building", 180_000),
         ("prop_demo_active", "home-contents", 60_000),
         ("prop_demo_active", "home-liability", 250_000)],
    )
    proposal_for_rating = {
        "insured_value": 180_000, "deductible": 2000, "risk_score": 30,
        "start_date": start.isoformat(), "end_date": end.isoformat(),
    }
    product_for_rating = {
        "id": DEMO_PRODUCT, "name": "Home Protection Demo", "line": "property", "currency": "USD",
        "base_rate": 0.0035, "deductible_min": 500, "rule_version": "demo-rating-2026.1",
    }
    selected_coverages = [
        {"id": "home-building", "name": "Building", "limit_amount": 500000,
         "rate_factor": 0.11, "selected_limit": 180000},
        {"id": "home-contents", "name": "Contents", "limit_amount": 150000,
         "rate_factor": 0.08, "selected_limit": 60000},
        {"id": "home-liability", "name": "Personal liability", "limit_amount": 250000,
         "rate_factor": 0.05, "selected_limit": 250000},
    ]
    premium_result = calculate_premium(product_for_rating, proposal_for_rating, selected_coverages)
    underwriting_result = evaluate_risk(proposal_for_rating, product_for_rating)
    premium = float(premium_result["premium"])
    rule_version = (
        f"rating:{premium_result['rule_version']};underwriting:{underwriting_result['rule_version']};"
        f"profile:{underwriting_result['profile_id']}:{underwriting_result['profile_rule_version']}"
    )
    quote_factors = {
        "premium": premium_result,
        "underwriting": underwriting_result,
    }
    connection.execute(
        "INSERT INTO quotes(id,proposal_id,premium,decision,factors_json,rule_version,decision_reason,created_at,decided_by) "
        "VALUES(?,?,?,?,?,?,?,?,?)",
        ("quote_demo_active", "prop_demo_active", premium, underwriting_result["decision"],
         json.dumps(quote_factors), rule_version, "Synthetic starter policy", created, "seed"),
    )
    connection.execute(
        "INSERT INTO policies(id,policy_number,proposal_id,customer_id,product_id,quote_id,state,premium,start_date,"
        "end_date,rule_version,issued_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("pol_demo_active", "ICP-DEMO-0001", "prop_demo_active", "cus_demo_active", DEMO_PRODUCT,
         "quote_demo_active", "ACTIVE", premium, start.isoformat(), end.isoformat(),
         rule_version, created, created),
    )
    create_invoice_schedule(connection, "pol_demo_active", premium, start.isoformat(), 4)
    ceded = round(premium * 0.2, 2)
    connection.execute(
        "INSERT INTO reinsurance_allocations(id,policy_id,treaty_id,ceded_premium,retained_premium,created_at) "
        "VALUES(?,?,?,?,?,?)",
        ("ri_demo_active", "pol_demo_active", DEMO_TREATY, ceded, round(premium - ceded, 2), created),
    )


def _refresh_demo_quote_snapshot(connection: Any) -> None:
    """Add newly versioned local profile evidence to the immutable synthetic starter decision."""
    quote = connection.execute("SELECT * FROM quotes WHERE id='quote_demo_active'").fetchone()
    if quote is None or ";profile:" in quote["rule_version"]:
        return
    proposal = dict(connection.execute(
        "SELECT * FROM proposals WHERE id=?", (quote["proposal_id"],)
    ).fetchone())
    product = dict(connection.execute("SELECT * FROM products WHERE id=?", (proposal["product_id"],)).fetchone())
    decision = evaluate_risk(proposal, product)
    old_factors = json.loads(quote["factors_json"])
    old_factors["underwriting"] = decision
    version = (
        f"{quote['rule_version']};profile:{decision['profile_id']}:{decision['profile_rule_version']}"
    )
    connection.execute(
        "UPDATE quotes SET decision=?,factors_json=?,rule_version=?,decision_reason=? WHERE id=?",
        (decision["decision"], json.dumps(old_factors, ensure_ascii=False, sort_keys=True),
         version, decision["reason"], quote["id"]),
    )
    connection.execute(
        "UPDATE policies SET rule_version=? WHERE quote_id=?",
        (version, quote["id"]),
    )
