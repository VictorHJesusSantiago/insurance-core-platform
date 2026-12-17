"""Command line entry point for seeding and serving the local operations demo."""

from __future__ import annotations

import argparse
import json
import logging
import sqlite3
import sys
from pathlib import Path

from . import __version__
from .api import OperationsApplication
from .seed import seed_demo
from .server import serve
from .store import Database


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="insurance-core",
        description="Run local insurance operations workflows with synthetic data and simulated integrations.",
    )
    parser.add_argument("command", choices=("serve", "seed", "check", "diagnostics"), nargs="?", default="serve")
    parser.add_argument("--db", default="var/insurance.db", help="SQLite database path")
    parser.add_argument("--host", default="127.0.0.1", help="Loopback host; remote binds are rejected")
    parser.add_argument("--port", type=int, default=8765, help="Local HTTP port")
    parser.add_argument("--no-seed", action="store_true", help="Do not insert synthetic demo records")
    parser.add_argument("--log-level", default="INFO", choices=("DEBUG", "INFO", "WARNING", "ERROR"))
    parser.add_argument("--version", action="version", version=f"insurance-core {__version__}")
    parser.epilog = "\n".join(f"{command}: {description}" for command, description in describe_commands().items())
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=normalize_log_level(args.log_level),
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    try:
        validate_port(args.port)
    except ValueError as error:
        raise SystemExit(str(error)) from error
    if not safe_host(args.host):
        raise SystemExit("--host must be localhost or 127.0.0.1")
    root = Path(__file__).resolve().parent.parent
    db_path = resolve_database_path(args.db, root)
    database = Database(db_path)
    if args.command == "check":
        result = database.integrity_report()
        print(json.dumps(result, indent=2))
        return 0 if result["ok"] else 2
    if args.command == "diagnostics":
        result = runtime_diagnostics(database, args.host, args.port, db_path)
        print(json.dumps(result, indent=2))
        return 0 if result["database"]["ok"] else 2
    counts = seed_demo(database) if not args.no_seed else database.table_counts()
    if args.command == "seed":
        print(json.dumps({"database": str(db_path), "counts": counts}, indent=2))
        return 0
    app = OperationsApplication(database, root / "web")
    serve(args.host, args.port, app)
    return 0


def resolve_database_path(value: str, project_root: Path) -> Path:
    """Resolve the default project-local SQLite location while respecting explicit paths."""
    candidate = Path(value).expanduser()
    return candidate if candidate.is_absolute() else project_root / candidate


def describe_commands() -> dict[str, str]:
    """Return concise operational descriptions used by help and documentation tooling."""
    return {
        "serve": "Start the loopback-only HTTP API and browser operations console.",
        "seed": "Create synthetic product, broker, treaty, proposal, policy, and billing examples.",
        "check": "Run SQLite integrity and foreign-key checks without inspecting customer values.",
        "diagnostics": "Show runtime, local binding, profile catalog, and database readiness.",
    }


def safe_host(value: str) -> bool:
    """Keep listener configuration bound to local names so demo credentials remain local."""
    return value in {"127.0.0.1", "localhost"}


def validate_port(value: int) -> int:
    """Reject invalid TCP ports before opening a listener socket."""
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 65535:
        raise ValueError("port must be an integer from 1 to 65535")
    return value


def normalize_log_level(value: str) -> int:
    """Map the bounded CLI choice to a standard logging level."""
    levels = {"DEBUG": logging.DEBUG, "INFO": logging.INFO,
              "WARNING": logging.WARNING, "ERROR": logging.ERROR}
    normalized = value.upper()
    if normalized not in levels:
        raise ValueError("log level must be DEBUG, INFO, WARNING, or ERROR")
    return levels[normalized]


def runtime_diagnostics(database: Database, host: str, port: int, db_path: Path) -> dict[str, object]:
    """Return an operator-safe readiness report without querying personal records."""
    from .underwriting_profiles import profile_metadata

    integrity = database.integrity_report()
    local_binding = safe_host(host) and 1 <= port <= 65535
    return {
        "platform": "insurance-core-platform",
        "python_version": sys.version.split()[0],
        "sqlite_version": sqlite3.sqlite_version,
        "database_path": str(db_path),
        "database": integrity,
        "listener": {"host": host, "port": port, "loopback_only": local_binding},
        "database_open": True,
        "readiness": "ready" if integrity["ok"] and local_binding else "blocked",
        "profile_catalog": profile_metadata(),
        "external_services": {"payments": "simulated", "brokers": "local adapter", "reinsurers": "local adapter"},
        "safety": {
            "synthetic_data_only": True,
            "real_policy_issue": False,
            "real_payment_transfer": False,
            "actuarial_advice": False,
        },
    }


if __name__ == "__main__":
    raise SystemExit(main())
