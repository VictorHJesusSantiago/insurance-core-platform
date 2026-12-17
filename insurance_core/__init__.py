"""Public embedding interface for local insurance operations and synthetic profiles."""

from __future__ import annotations

from pathlib import Path
from typing import Any

__version__ = "0.1.0"
PLATFORM_NAME = "Insurance Core Platform"
RUN_MODE = "local-simulation"
THIRD_PARTY_RUNTIME_DEPENDENCIES: tuple[str, ...] = ()
SUPPORTED_OPERATIONS = (
    "product-configuration",
    "proposal-intake",
    "explainable-pricing",
    "versioned-underwriting",
    "policy-issuance",
    "endorsements",
    "renewals",
    "cancellations",
    "billing",
    "claim-review",
    "document-metadata",
    "adjuster-work",
    "reinsurance-simulation",
    "policyholder-service",
    "synthetic-reports",
)
MODULE_DESCRIPTIONS = {
    "access": "Named role scopes, ownership rules, and response masking.",
    "api": "Authenticated JSON routes and idempotent command handling.",
    "billing": "Invoice schedules and local simulated collection.",
    "catalog": "Product, coverage, and broker channel setup.",
    "claims": "Claim states, analysis evidence, and simulated settlement.",
    "documents": "Metadata-only evidence registration and retrieval.",
    "operations": "Adjuster tasks, reserves, fraud review, and service cases.",
    "policies": "Policy issuance, endorsement, renewal, and cancellation.",
    "pricing": "Factor-level premium explanations for synthetic products.",
    "proposals": "Risk intake, quote decisions, and snapshots.",
    "reports": "Portfolio and billing aggregates.",
    "seed": "Repeatable synthetic starter records.",
    "server": "Loopback HTTP service and local browser console.",
    "store": "SQLite schema, transaction boundaries, and integrity checks.",
    "underwriting": "Rule-versioned routing and factor explanations.",
    "underwriting_profiles": "Lazy-loaded synthetic 101-factor profiles.",
    "util": "Identifiers, time, monetary rounding, and redacted audit rows.",
    "validation": "Request fields, dates, numeric bounds, and data masking.",
}


def module_catalog() -> list[dict[str, str]]:
    """Return a stable public overview of platform service boundaries."""
    return [
        {"name": name, "responsibility": description}
        for name, description in sorted(MODULE_DESCRIPTIONS.items())
    ]


def runtime_metadata() -> dict[str, Any]:
    """Describe the runtime without revealing local file or customer information."""
    return {
        "name": PLATFORM_NAME,
        "version": __version__,
        "mode": RUN_MODE,
        "python_minimum": "3.12",
        "storage": "SQLite",
        "runtime_dependencies": list(THIRD_PARTY_RUNTIME_DEPENDENCIES),
        "supported_operations": list(SUPPORTED_OPERATIONS),
        "external_network_calls": False,
    }


def open_database(path: str | Path):
    """Create the SQLite adapter using the same schema and constraints as the CLI."""
    from .store import Database

    return Database(Path(path))


def create_application(database_path: str | Path, static_root: str | Path | None = None):
    """Build an API application for an embedding caller with explicit local paths."""
    from .api import OperationsApplication

    database = open_database(database_path)
    if static_root is None:
        static_root = Path(__file__).resolve().parent.parent / "web"
    return OperationsApplication(database, Path(static_root))


def create_synthetic_seed(database: Any) -> dict[str, int]:
    """Populate a database through the documented repeatable demo seeder."""
    from .seed import seed_demo

    return seed_demo(database)


def underwriting_profile_metadata() -> dict[str, Any]:
    """Load the light profile catalog metadata without importing all profile code."""
    from .underwriting_profiles import profile_metadata

    return profile_metadata()


def validate_local_paths(database_path: str | Path, static_root: str | Path) -> tuple[Path, Path]:
    """Normalize explicit paths and reject empty locations before a caller starts."""
    database = Path(database_path).expanduser().resolve()
    static = Path(static_root).expanduser().resolve()
    if not database.name or database.name in {".", ".."}:
        raise ValueError("Database path must identify a file.")
    if not static.exists() or not static.is_dir():
        raise ValueError("Static root must be an existing directory.")
    return database, static


def is_demo_only() -> bool:
    """Provide an explicit guard for callers that need the safety declaration."""
    return RUN_MODE == "local-simulation"


def operation_supported(name: str) -> bool:
    """Check a public operation slug without importing the corresponding service."""
    return isinstance(name, str) and name in SUPPORTED_OPERATIONS


def module_description(name: str) -> str | None:
    """Return one service description or None for an unknown module key."""
    if not isinstance(name, str):
        return None
    return MODULE_DESCRIPTIONS.get(name)


def dependency_report() -> dict[str, Any]:
    """Return a truthful standard-library dependency report for local deployment."""
    return {
        "runtime_dependency_count": len(THIRD_PARTY_RUNTIME_DEPENDENCIES),
        "runtime_dependencies": list(THIRD_PARTY_RUNTIME_DEPENDENCIES),
        "optional_tooling": ["ruff", "node"],
        "database_driver": "sqlite3",
        "browser_runtime": "native HTML, CSS, and JavaScript",
    }


__all__ = [
    "MODULE_DESCRIPTIONS",
    "PLATFORM_NAME",
    "RUN_MODE",
    "SUPPORTED_OPERATIONS",
    "__version__",
    "create_application",
    "create_synthetic_seed",
    "dependency_report",
    "is_demo_only",
    "module_catalog",
    "module_description",
    "open_database",
    "operation_supported",
    "runtime_metadata",
    "underwriting_profile_metadata",
    "validate_local_paths",
]
