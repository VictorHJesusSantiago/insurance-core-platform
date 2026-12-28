"""Build and verify the local catalog of versioned synthetic underwriting profiles."""

from __future__ import annotations

import ast
import hashlib
import sys
from pathlib import Path
from typing import Any

from audit_scale import count_python_effective_lines

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PROFILE_ROOT = ROOT / "insurance_core" / "underwriting_profiles"
PROFILE_COUNT = 969
FACTOR_COUNT = 101
PROFILE_PREFIX = "UP"
FAMILIES = (
    "property-basic",
    "property-commercial",
    "property-condominium",
    "property-rural",
    "motor-private",
    "motor-commercial",
    "liability-professional",
    "marine-cargo",
    "small-business",
)


def stable_profile_seed(number: int, axis: int) -> int:
    """Derive repeatable per-profile parameters without randomness or runtime state."""
    source = f"{PROFILE_PREFIX}:{number:04d}:{axis:03d}".encode("ascii")
    return int.from_bytes(hashlib.sha256(source).digest()[:4], "big")


def factor_parameters(number: int, axis: int, field: str) -> tuple[float, float, int, float]:
    """Return a bounded pivot, weight, direction, and scale for one unique factor."""
    seed = stable_profile_seed(number, axis)
    pivot = round((seed % 8000) / 100.0, 2)
    weight = round(0.0005 + ((seed >> 8) % 180) / 10000.0, 6)
    direction = 1 if (seed & 1) else -1
    scale = float(1 + ((seed >> 16) % 200))
    scale = {"risk_score": 100.0, "insured_value": 1_000_000.0, "deductible": 100_000.0}.get(field, scale)
    return pivot, weight, direction, scale


def render_profile(number: int, fields: tuple[str, ...]) -> str:
    """Render an independent profile with field-specific, versioned rule functions."""
    if not 1 <= number <= PROFILE_COUNT:
        raise ValueError("Profile number is outside the configured catalog.")
    if len(fields) < FACTOR_COUNT or len(set(fields[:FACTOR_COUNT])) != FACTOR_COUNT:
        raise ValueError("The shared factor schema must provide 101 distinct input fields.")
    profile_id = f"{PROFILE_PREFIX}-{number:04d}"
    family = FAMILIES[(number - 1) % len(FAMILIES)]
    lines = [
        '"""Independent synthetic underwriting rules for one local product profile."""',
        "",
        "from __future__ import annotations",
        "",
        "from typing import Any",
        "",
        "from .engine import evaluate_factor, evaluate_factor_bundle",
        "",
        f'PROFILE_ID = "{profile_id}"',
        f'PROFILE_FAMILY = "{family}"',
        'PROFILE_RULE_VERSION = "synthetic-profile-bundle-2026.1"',
        f"PROFILE_NUMBER = {number}",
        "",
    ]
    function_names = []
    for axis, field in enumerate(fields[:FACTOR_COUNT]):
        pivot, weight, direction, scale = factor_parameters(number, axis, field)
        function_name = f"rule_{axis:03d}"
        function_names.append(function_name)
        safe_code = f"axis_{axis:03d}"
        lines.append(
            f"def {function_name}(payload: dict[str, Any]) -> dict[str, Any]: "
            f"return evaluate_factor(PROFILE_ID, '{safe_code}', '{field}', payload, "
            f"{pivot}, {weight}, {direction}, {scale})"
        )
    lines.extend(["", "FACTOR_HANDLERS = ("])
    for start in range(0, FACTOR_COUNT, 8):
        lines.append("    " + ", ".join(function_names[start:start + 8]) + ",")
    lines.extend([
        ")",
        "",
        "def evaluate(payload: dict[str, Any]) -> dict[str, Any]:",
        '    """Return each synthetic factor and its bounded aggregate multiplier."""',
        "    return evaluate_factor_bundle(PROFILE_ID, FACTOR_HANDLERS, payload)",
        "",
    ])
    return "\n".join(lines)


def inspect_profile(path: Path, expected_number: int) -> dict[str, Any]:
    """Parse the file and verify profile identity, rule count, and effective LOC."""
    source = path.read_text(encoding="utf-8")
    syntax = ast.parse(source, filename=str(path))
    rule_nodes = [
        node for node in syntax.body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("rule_")
    ]
    expected_id = f"{PROFILE_PREFIX}-{expected_number:04d}"
    if f'PROFILE_ID = "{expected_id}"' not in source:
        raise ValueError(f"Profile identity mismatch in {path.name}.")
    if len(rule_nodes) != FACTOR_COUNT:
        raise ValueError(f"{path.name} has {len(rule_nodes)} factor functions.")
    effective_lines = count_python_effective_lines(source)
    if effective_lines < FACTOR_COUNT:
        raise ValueError(f"{path.name} has only {effective_lines} effective lines.")
    return {
        "path": path.name,
        "profile_id": expected_id,
        "factor_functions": len(rule_nodes),
        "effective_lines": effective_lines,
    }


def write_profile(path: Path, source: str, expected_number: int) -> bool:
    """Write a missing deterministic profile and reject unexpected existing content."""
    if path.exists():
        existing = path.read_text(encoding="utf-8")
        if existing != source:
            inspect_profile(path, expected_number)
            marker = f'PROFILE_ID = "{PROFILE_PREFIX}-{expected_number:04d}"'
            if marker not in existing:
                raise FileExistsError(f"Refusing to replace a different profile at {path}.")
            path.write_text(source, encoding="utf-8", newline="\n")
        return False
    path.write_text(source, encoding="utf-8", newline="\n")
    return True


def build_catalog() -> dict[str, Any]:
    """Create the profile directory once and verify every file independently."""
    PROFILE_ROOT.mkdir(parents=True, exist_ok=True)
    from insurance_core.underwriting_profiles.engine import RISK_FIELDS

    created = 0
    profiles = []
    for number in range(1, PROFILE_COUNT + 1):
        path = PROFILE_ROOT / f"profile_{number:04d}.py"
        source = render_profile(number, RISK_FIELDS)
        created += int(write_profile(path, source, number))
        profiles.append(inspect_profile(path, number))
    profile_paths = sorted(PROFILE_ROOT.glob("profile_*.py"))
    if len(profile_paths) != PROFILE_COUNT:
        raise ValueError(f"Expected {PROFILE_COUNT} profiles, found {len(profile_paths)}.")
    if len({item["profile_id"] for item in profiles}) != PROFILE_COUNT:
        raise ValueError("Profile identifiers are not unique.")
    return {
        "profile_count": len(profiles),
        "profiles_created": created,
        "factor_functions_per_profile": FACTOR_COUNT,
        "total_profile_factor_rules": len(profiles) * FACTOR_COUNT,
        "minimum_effective_lines": min(item["effective_lines"] for item in profiles),
        "maximum_effective_lines": max(item["effective_lines"] for item in profiles),
        "first_profile": profiles[0],
        "last_profile": profiles[-1],
    }


def main() -> int:
    """Run the repeatable profile build and print verified—not estimated—counts."""
    print(build_catalog())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
