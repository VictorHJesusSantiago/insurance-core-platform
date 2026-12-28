"""Refresh source-derived README counts and validate the three language guides."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any

from audit_scale import audit_project

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SECTIONS = 17
LINE_MINIMUM = 550
LINE_MAXIMUM = 900


def count_test_methods(root: Path) -> int:
    """Count test functions from the AST instead of trusting a copied total."""
    count = 0
    test_root = root / "tests"
    for source_path in sorted(test_root.glob("test_*.py")):
        syntax = ast.parse(source_path.read_text(encoding="utf-8"))
        count += sum(
            1
            for node in ast.walk(syntax)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name.startswith("test_")
        )
    return count


def replace_once(text: str, pattern: str, replacement: str, label: str) -> str:
    """Replace one generated metric and fail if the README layout has drifted."""
    updated, count = re.subn(pattern, replacement, text, count=1, flags=re.MULTILINE)
    if count != 1:
        raise ValueError(f"Expected one {label} field, found {count}.")
    return updated


def metric_replacements(content: str, audit: dict[str, Any], test_count: int) -> str:
    """Bring badges, metrics, and test prose in sync with current source files."""
    numeric_fields = (
        (r"(code%2Ftest%20candidates-)\d+(-607D8B)", audit["candidate_file_count"], "candidate badge"),
        (r"(files%20at%20101%2B%20lines-)\d+(-2E7D32)", audit["passing_file_count"], "passing badge"),
        (r"(files%20below%20threshold-)\d+(-B71C1C)", audit["failing_file_count"], "short badge"),
        (r"(test%20methods-)\d+(-6A1B9A)", test_count, "test badge"),
    )
    for pattern, value, label in numeric_fields:
        content = replace_once(content, pattern, rf"\g<1>{value}\g<2>", label)

    table_metrics = (
        ("Auditor candidates under source, tests, tools, and browser script roots.", audit["candidate_file_count"], "candidate table"),
        ("Each has at least 101 effective non-comment lines.", audit["passing_file_count"], "passing table"),
        ("Listed individually by `python tools/audit_scale.py`.", audit["failing_file_count"], "short table"),
        ("Sum of effective lines in passing files.", audit["passing_effective_line_total"], "line total"),
        ("Test methods discovered from `tests/test_*.py`.", test_count, "test count table"),
    )
    for description, value, label in table_metrics:
        pattern = rf"(?m)^(\|[^\n|]*\| )\d+( \| {re.escape(description)} \|)$"
        content = replace_once(content, pattern, rf"\g<1>{value}\g<2>", label)

    requirement_state = "MET" if audit["scale_requirement_met"] else "NOT MET"
    content = replace_once(
        content,
        r"(?m)^(\| Scale requirement \| )(?:MET|NOT MET)( \| Requires 1,001 passing files and no short candidate\. \|)$",
        rf"\g<1>{requirement_state}\g<2>",
        "scale status",
    )
    content = replace_once(
        content,
        r"Verified test methods at documentation generation: \*\*\d+\*\*\.",
        f"Verified test methods at documentation generation: **{test_count}**.",
        "verified test prose",
    )
    content = re.sub(r"Run \d+ automated test methods\.", f"Run {test_count} automated test methods.", content)
    content = re.sub(r"Executar \d+ métodos de teste automatizados\.", f"Executar {test_count} métodos de teste automatizados.", content)
    content = re.sub(r"Ejecutar \d+ métodos de prueba automatizados\.", f"Ejecutar {test_count} métodos de prueba automatizados.", content)
    content = replace_once(
        content,
        r"(<td>unittest</td><td>Python standard library</td><td>)\d+ automated test methods\.</td>",
        rf"\g<1>{test_count} automated test methods.</td>",
        "technology table test count",
    )
    return content


def markdown_slug(title: str) -> str:
    """Match the plain heading anchors used by the generated section index."""
    normalized = title.lower().replace("&", "and")
    normalized = "".join(character for character in normalized if character.isalnum() or character in " -")
    return "-".join(normalized.split())


def validate_document(path: Path, content: str) -> dict[str, int]:
    """Check document size, section wrappers, code blocks, and local anchors."""
    lines = content.splitlines()
    headings = [line[3:] for line in lines if line.startswith("## ")]
    summaries = [line for line in lines if line.startswith("<summary>")]
    details_open = [line for line in lines if line == "<details>"]
    details_close = [line for line in lines if line == "</details>"]
    if not LINE_MINIMUM <= len(lines) <= LINE_MAXIMUM:
        raise ValueError(f"{path.name} has {len(lines)} lines; expected {LINE_MINIMUM}-{LINE_MAXIMUM}.")
    if any(len(group) != EXPECTED_SECTIONS for group in (headings, summaries, details_open, details_close)):
        raise ValueError(f"{path.name} must have {EXPECTED_SECTIONS} equally wrapped sections.")

    heading_anchors = {markdown_slug(title) for title in headings}
    link_anchors = set(re.findall(r"\]\(#([^)]+)\)", content))
    missing_anchors = link_anchors - heading_anchors
    if missing_anchors:
        raise ValueError(f"{path.name} has broken local anchors: {sorted(missing_anchors)}")

    code_fences = sum(line.startswith("```") for line in lines)
    if code_fences % 2:
        raise ValueError(f"{path.name} has an unclosed fenced block.")
    if content.count('rowspan="') != 5:
        raise ValueError(f"{path.name} technology table is missing grouped row spans.")
    return {
        "lines": len(lines),
        "sections": len(headings),
        "local_anchors": len(link_anchors),
        "code_fences": code_fences,
    }


def refresh_one(path: Path, audit: dict[str, Any], test_count: int) -> dict[str, int]:
    """Update generated source counts, validate, then persist UTF-8 Markdown."""
    original = path.read_text(encoding="utf-8")
    refreshed = metric_replacements(original, audit, test_count)
    results = validate_document(path, refreshed)
    if refreshed != original:
        path.write_text(refreshed, encoding="utf-8", newline="\n")
    return results


def refresh_all(root: Path = ROOT) -> dict[str, Any]:
    """Refresh all language copies and check their section structure is aligned."""
    audit = audit_project(root)
    test_count = count_test_methods(root)
    paths = (root / "README.md", root / "README_PT.md", root / "README_ES.md")
    results = {path.name: refresh_one(path, audit, test_count) for path in paths}
    if len({item["sections"] for item in results.values()}) != 1:
        raise ValueError("The translated guides have different section counts.")
    return {
        "documents": results,
        "source_candidates": audit["candidate_file_count"],
        "passing_source_files": audit["passing_file_count"],
        "short_source_files": audit["failing_file_count"],
        "passing_effective_lines": audit["passing_effective_line_total"],
        "test_methods": test_count,
        "scale_requirement_met": audit["scale_requirement_met"],
    }


def main() -> int:
    """Provide a reproducible refresh and validation command for maintainers."""
    try:
        result = refresh_all()
    except (OSError, ValueError, SyntaxError) as error:
        raise SystemExit(str(error)) from error
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
