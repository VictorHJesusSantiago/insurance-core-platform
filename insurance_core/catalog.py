"""Product, coverage, and broker channel configuration operations."""

from __future__ import annotations

from typing import Any

from .models import DomainError, Principal, row_dict, rows_dict
from .util import now_utc, record_audit
from .validation import bounded_number, required_text


def list_products(connection: Any, active_only: bool = True) -> list[dict[str, Any]]:
    condition = "WHERE active = 1" if active_only else ""
    products = rows_dict(connection.execute(f"SELECT * FROM products {condition} ORDER BY name"))
    for product in products:
        product["coverages"] = rows_dict(connection.execute(
            "SELECT id, name, limit_amount, rate_factor, required FROM coverages "
            "WHERE product_id = ? ORDER BY required DESC, name",
            (product["id"],),
        ))
    return products


def get_product(connection: Any, product_id: str) -> dict[str, Any]:
    product = row_dict(connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone())
    if product is None:
        raise DomainError("Product was not found.", 404, "not_found")
    product["coverages"] = rows_dict(connection.execute(
        "SELECT * FROM coverages WHERE product_id = ? ORDER BY name", (product_id,)
    ))
    return product


def create_product(connection: Any, principal: Principal, payload: dict[str, Any]) -> dict[str, Any]:
    product_id = required_text(payload, "id", "Product code", 32).lower()
    name = required_text(payload, "name", "Product name", 100)
    line = required_text(payload, "line", "Product line", 40).lower()
    currency = required_text(payload, "currency", "Currency", 3).upper()
    base_rate = bounded_number(payload, "base_rate", "Base rate", 0.00001, 0.5)
    deductible_min = bounded_number(payload, "deductible_min", "Minimum deductible", 0, 100_000)
    coverages = payload.get("coverages", [])
    if not isinstance(coverages, list) or not 1 <= len(coverages) <= 20:
        raise DomainError("A product must define between 1 and 20 coverages.", 422, "validation_error")
    created = now_utc()
    try:
        connection.execute(
            "INSERT INTO products(id,name,line,currency,base_rate,deductible_min,rule_version,active,created_at) "
            "VALUES(?,?,?,?,?,?,?,1,?)",
            (product_id, name, line, currency, base_rate, deductible_min, "demo-rating-2026.1", created),
        )
    except Exception as exc:
        if "UNIQUE" in str(exc):
            raise DomainError("Product code already exists.", 409, "duplicate_product") from exc
        raise
    made_coverages = []
    for index, item in enumerate(coverages, 1):
        if not isinstance(item, dict):
            raise DomainError("Each coverage must be an object.", 422, "validation_error")
        coverage_name = required_text(item, "name", "Coverage name", 80)
        limit_amount = bounded_number(item, "limit_amount", "Coverage limit", 1, 50_000_000)
        factor = bounded_number(item, "rate_factor", "Coverage factor", 0.01, 3.0)
        coverage_id = f"{product_id}-cov-{index:02d}"
        required = bool(item.get("required", False))
        connection.execute(
            "INSERT INTO coverages(id,product_id,name,limit_amount,rate_factor,required) VALUES(?,?,?,?,?,?)",
            (coverage_id, product_id, coverage_name, limit_amount, factor, int(required)),
        )
        made_coverages.append({"id": coverage_id, "name": coverage_name, "limit_amount": limit_amount})
    record_audit(connection, principal, "product.created", "product", product_id, {"line": line})
    return {"id": product_id, "name": name, "line": line, "coverages": made_coverages}


def update_product(connection: Any, principal: Principal, product_id: str,
                   payload: dict[str, Any]) -> dict[str, Any]:
    """Publish a new product-rule version while retaining earlier quote snapshots."""
    current = row_dict(connection.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone())
    if current is None:
        raise DomainError("Product was not found.", 404, "not_found")
    rule_version = required_text(payload, "rule_version", "New rule version", 48)
    if rule_version == current["rule_version"]:
        raise DomainError("Product changes require a new rule version.", 422, "rule_version_required")
    name = required_text(payload, "name", "Product name", 100) if "name" in payload else current["name"]
    base_rate = bounded_number(payload, "base_rate", "Base rate", 0.00001, 0.5, current["base_rate"])
    deductible_min = bounded_number(payload, "deductible_min", "Minimum deductible", 0, 100_000,
                                    current["deductible_min"])
    active = payload.get("active", bool(current["active"]))
    if not isinstance(active, bool):
        raise DomainError("Product active must be true or false.", 422, "validation_error")
    connection.execute(
        "UPDATE products SET name=?,base_rate=?,deductible_min=?,rule_version=?,active=? WHERE id=?",
        (name, base_rate, deductible_min, rule_version, int(active), product_id),
    )
    changed_coverages: list[dict[str, Any]] = []
    submitted = payload.get("coverages", [])
    if not isinstance(submitted, list) or len(submitted) > 20:
        raise DomainError("Coverage updates must be a list with at most 20 entries.", 422, "validation_error")
    for item in submitted:
        if not isinstance(item, dict):
            raise DomainError("Each coverage update must be an object.", 422, "validation_error")
        coverage_id = required_text(item, "id", "Coverage code", 48).lower()
        old = row_dict(connection.execute(
            "SELECT * FROM coverages WHERE id=? AND product_id=?", (coverage_id, product_id)
        ).fetchone())
        coverage_name = required_text(item, "name", "Coverage name", 80)
        limit_amount = bounded_number(item, "limit_amount", "Coverage limit", 1, 50_000_000)
        factor = bounded_number(item, "rate_factor", "Coverage factor", 0.01, 3.0)
        required = item.get("required", bool(old["required"]) if old else False)
        if not isinstance(required, bool):
            raise DomainError("Coverage required must be true or false.", 422, "validation_error")
        if old is None:
            connection.execute(
                "INSERT INTO coverages(id,product_id,name,limit_amount,rate_factor,required) VALUES(?,?,?,?,?,?)",
                (coverage_id, product_id, coverage_name, limit_amount, factor, int(required)),
            )
            operation = "added"
        else:
            connection.execute(
                "UPDATE coverages SET name=?,limit_amount=?,rate_factor=?,required=? WHERE id=? AND product_id=?",
                (coverage_name, limit_amount, factor, int(required), coverage_id, product_id),
            )
            operation = "updated"
        changed_coverages.append({"id": coverage_id, "operation": operation})
    record_audit(connection, principal, "product.version_published", "product", product_id,
                 {"rule_version": rule_version, "active": active, "coverage_changes": changed_coverages})
    result = get_product(connection, product_id)
    result["changed_coverages"] = changed_coverages
    return result


def list_brokers(connection: Any) -> list[dict[str, Any]]:
    return rows_dict(connection.execute(
        "SELECT id, name, commission_rate, active, created_at FROM broker_channels WHERE active = 1 ORDER BY name"
    ))


def create_broker(connection: Any, principal: Principal, payload: dict[str, Any]) -> dict[str, Any]:
    broker_id = required_text(payload, "id", "Broker code", 40).lower()
    name = required_text(payload, "name", "Broker name", 100)
    commission = bounded_number(payload, "commission_rate", "Commission rate", 0, 0.4)
    connection.execute(
        "INSERT INTO broker_channels(id,name,commission_rate,active,created_at) VALUES(?,?,?,1,?)",
        (broker_id, name, commission, now_utc()),
    )
    record_audit(connection, principal, "broker.created", "broker", broker_id, {"commission_rate": commission})
    return {"id": broker_id, "name": name, "commission_rate": commission, "active": True}
