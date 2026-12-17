"""SQLite storage, schema creation, and transaction boundaries."""

from __future__ import annotations

import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS products (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, line TEXT NOT NULL, currency TEXT NOT NULL,
  base_rate REAL NOT NULL CHECK(base_rate > 0), deductible_min REAL NOT NULL,
  rule_version TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS coverages (
  id TEXT PRIMARY KEY, product_id TEXT NOT NULL REFERENCES products(id), name TEXT NOT NULL,
  limit_amount REAL NOT NULL CHECK(limit_amount > 0), rate_factor REAL NOT NULL CHECK(rate_factor > 0),
  required INTEGER NOT NULL DEFAULT 0, UNIQUE(product_id, name)
);
CREATE TABLE IF NOT EXISTS customers (
  id TEXT PRIMARY KEY, display_name TEXT NOT NULL, email TEXT NOT NULL, phone TEXT NOT NULL,
  tax_id TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS broker_channels (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, commission_rate REAL NOT NULL,
  active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS proposals (
  id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(id), product_id TEXT NOT NULL REFERENCES products(id),
  broker_id TEXT REFERENCES broker_channels(id), state TEXT NOT NULL, start_date TEXT NOT NULL,
  end_date TEXT NOT NULL, insured_value REAL NOT NULL, deductible REAL NOT NULL,
  risk_score REAL NOT NULL, created_by TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
  renewed_from TEXT
);
CREATE TABLE IF NOT EXISTS proposal_coverages (
  proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
  coverage_id TEXT NOT NULL REFERENCES coverages(id), selected_limit REAL NOT NULL,
  PRIMARY KEY(proposal_id, coverage_id)
);
CREATE TABLE IF NOT EXISTS quotes (
  id TEXT PRIMARY KEY, proposal_id TEXT NOT NULL REFERENCES proposals(id), premium REAL NOT NULL,
  decision TEXT NOT NULL, factors_json TEXT NOT NULL, rule_version TEXT NOT NULL,
  decision_reason TEXT NOT NULL, created_at TEXT NOT NULL, decided_by TEXT
);
CREATE TABLE IF NOT EXISTS policies (
  id TEXT PRIMARY KEY, policy_number TEXT NOT NULL UNIQUE, proposal_id TEXT NOT NULL REFERENCES proposals(id),
  customer_id TEXT NOT NULL REFERENCES customers(id), product_id TEXT NOT NULL REFERENCES products(id),
  quote_id TEXT NOT NULL REFERENCES quotes(id), state TEXT NOT NULL, premium REAL NOT NULL,
  start_date TEXT NOT NULL, end_date TEXT NOT NULL, rule_version TEXT NOT NULL,
  issued_at TEXT NOT NULL, updated_at TEXT NOT NULL, renewed_from TEXT REFERENCES policies(id)
);
CREATE TABLE IF NOT EXISTS endorsements (
  id TEXT PRIMARY KEY, policy_id TEXT NOT NULL REFERENCES policies(id), description TEXT NOT NULL,
  premium_delta REAL NOT NULL, reason TEXT NOT NULL, created_by TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS invoices (
  id TEXT PRIMARY KEY, policy_id TEXT NOT NULL REFERENCES policies(id), total REAL NOT NULL,
  state TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS installments (
  id TEXT PRIMARY KEY, invoice_id TEXT NOT NULL REFERENCES invoices(id), sequence INTEGER NOT NULL,
  amount REAL NOT NULL, due_date TEXT NOT NULL, state TEXT NOT NULL, paid_at TEXT,
  payment_reference TEXT, UNIQUE(invoice_id, sequence)
);
CREATE TABLE IF NOT EXISTS claims (
  id TEXT PRIMARY KEY, claim_number TEXT NOT NULL UNIQUE, policy_id TEXT NOT NULL REFERENCES policies(id),
  customer_id TEXT NOT NULL REFERENCES customers(id), state TEXT NOT NULL, loss_date TEXT NOT NULL,
  reported_amount REAL NOT NULL, approved_amount REAL, description TEXT NOT NULL,
  analysis_json TEXT NOT NULL, rule_version TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS documents (
  id TEXT PRIMARY KEY, claim_id TEXT REFERENCES claims(id), policy_id TEXT REFERENCES policies(id),
  name TEXT NOT NULL, media_type TEXT NOT NULL, byte_size INTEGER NOT NULL, checksum TEXT NOT NULL,
  classification TEXT NOT NULL, uploaded_by TEXT NOT NULL, created_at TEXT NOT NULL,
  CHECK(claim_id IS NOT NULL OR policy_id IS NOT NULL)
);
CREATE TABLE IF NOT EXISTS adjuster_tasks (
  id TEXT PRIMARY KEY, claim_id TEXT NOT NULL REFERENCES claims(id), title TEXT NOT NULL,
  assigned_to TEXT, priority TEXT NOT NULL, state TEXT NOT NULL, due_date TEXT NOT NULL,
  notes TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reserves (
  id TEXT PRIMARY KEY, claim_id TEXT NOT NULL REFERENCES claims(id), amount REAL NOT NULL,
  reason TEXT NOT NULL, created_by TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fraud_signals (
  id TEXT PRIMARY KEY, claim_id TEXT NOT NULL REFERENCES claims(id), signal_code TEXT NOT NULL,
  severity TEXT NOT NULL, explanation TEXT NOT NULL, score INTEGER NOT NULL,
  created_at TEXT NOT NULL, UNIQUE(claim_id, signal_code)
);
CREATE TABLE IF NOT EXISTS reinsurance_treaties (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, treaty_type TEXT NOT NULL, attachment REAL NOT NULL,
  limit_amount REAL NOT NULL, share REAL NOT NULL, active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS reinsurance_allocations (
  id TEXT PRIMARY KEY, policy_id TEXT NOT NULL REFERENCES policies(id), treaty_id TEXT NOT NULL REFERENCES reinsurance_treaties(id),
  ceded_premium REAL NOT NULL, retained_premium REAL NOT NULL, created_at TEXT NOT NULL,
  UNIQUE(policy_id, treaty_id)
);
CREATE TABLE IF NOT EXISTS service_cases (
  id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(id), policy_id TEXT REFERENCES policies(id),
  subject TEXT NOT NULL, category TEXT NOT NULL, status TEXT NOT NULL, priority TEXT NOT NULL,
  description TEXT NOT NULL, owner TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, actor TEXT NOT NULL, role TEXT NOT NULL,
  action TEXT NOT NULL, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL,
  details_json TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS idempotency_records (
  actor TEXT NOT NULL, route TEXT NOT NULL, key TEXT NOT NULL, request_hash TEXT NOT NULL,
  status_code INTEGER NOT NULL, response_json TEXT NOT NULL, created_at TEXT NOT NULL,
  PRIMARY KEY(actor, route, key)
);
CREATE TABLE IF NOT EXISTS payment_simulations (
  id TEXT PRIMARY KEY, installment_id TEXT REFERENCES installments(id), claim_id TEXT REFERENCES claims(id),
  policy_id TEXT REFERENCES policies(id),
  direction TEXT NOT NULL, amount REAL NOT NULL, reference TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL, created_at TEXT NOT NULL,
  CHECK(installment_id IS NOT NULL OR claim_id IS NOT NULL OR policy_id IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS ix_proposals_state ON proposals(state, created_at);
CREATE INDEX IF NOT EXISTS ix_policies_customer ON policies(customer_id, state);
CREATE INDEX IF NOT EXISTS ix_claims_state ON claims(state, updated_at);
CREATE INDEX IF NOT EXISTS ix_installments_due ON installments(state, due_date);
CREATE INDEX IF NOT EXISTS ix_audit_entity ON audit_events(entity_type, entity_id, created_at);
CREATE UNIQUE INDEX IF NOT EXISTS ux_one_policy_renewal ON proposals(renewed_from)
  WHERE renewed_from IS NOT NULL AND state != 'WITHDRAWN';
"""


class Database:
    """A small SQLite unit-of-work that serializes writes and enables foreign keys."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._write_lock = threading.RLock()
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=15, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 15000")
        return connection

    def initialize(self) -> None:
        with self._write_lock:
            connection = self.connect()
            try:
                connection.executescript(SCHEMA)
                connection.execute("PRAGMA journal_mode = WAL")
            finally:
                connection.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Yield an exclusive, rollback-safe connection for one business command."""
        with self._write_lock:
            connection = self.connect()
            try:
                connection.execute("BEGIN IMMEDIATE")
                yield connection
                connection.commit()
            except Exception:
                connection.rollback()
                raise
            finally:
                connection.close()

    @contextmanager
    def read(self) -> Iterator[sqlite3.Connection]:
        connection = self.connect()
        try:
            yield connection
        finally:
            connection.close()

    def table_counts(self) -> dict[str, int]:
        tables = (
            "products", "coverages", "customers", "proposals", "quotes", "policies",
            "invoices", "installments", "claims", "documents", "adjuster_tasks",
            "reserves", "fraud_signals", "service_cases", "audit_events",
        )
        with self.read() as connection:
            return {
                table: int(connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
                for table in tables
            }

    def integrity_report(self) -> dict[str, object]:
        """Check SQLite page consistency and foreign-key relationships without reading PII."""
        with self.read() as connection:
            integrity_rows = [row[0] for row in connection.execute("PRAGMA integrity_check")]
            foreign_key_rows = [
                {"table": row[0], "rowid": row[1], "parent": row[2]}
                for row in connection.execute("PRAGMA foreign_key_check")
            ]
            sqlite_version = connection.execute("SELECT sqlite_version()").fetchone()[0]
            journal_mode = connection.execute("PRAGMA journal_mode").fetchone()[0]
        integrity_ok = integrity_rows == ["ok"]
        return {
            "ok": integrity_ok and not foreign_key_rows,
            "integrity": integrity_rows,
            "foreign_key_violations": foreign_key_rows,
            "sqlite_version": sqlite_version,
            "journal_mode": journal_mode,
            "table_counts": self.table_counts(),
            "database_path": str(self.path),
        }
