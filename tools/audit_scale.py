"""Reproducibly list first-party code and tests meeting the requested scale limits."""

from __future__ import annotations

import argparse
import ast
import io
import json
import tokenize
from pathlib import Path
from typing import Any

SOURCE_ROOTS = {"insurance_core", "tests", "tools", "web"}
EXCLUDED_PARTS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules", "vendor", "vendored",
    "generated", "build", "dist", "target", "coverage", "site-packages", "var",
}
PYTHON_ROOTS = {"insurance_core", "tests", "tools"}
WEB_EXTENSIONS = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx"}
MINIMUM_EFFECTIVE_LINES = 101
MINIMUM_FILES = 1001


def _docstring_spans(tree: ast.AST) -> set[int]:
    spans: set[int] = set()
    nodes = [tree, *ast.walk(tree)]
    for node in nodes:
        body = getattr(node, "body", None)
        if not isinstance(body, list) or not body:
            continue
        first = body[0]
        if not isinstance(first, ast.Expr) or not isinstance(first.value, ast.Constant):
            continue
        if not isinstance(first.value.value, str):
            continue
        start = getattr(first, "lineno", 1)
        end = getattr(first, "end_lineno", start)
        spans.update(range(start, end + 1))
    return spans


def count_python_effective_lines(source: str) -> int:
    """Count physical lines containing tokens, excluding blank lines, comments, and docstrings."""
    tree = ast.parse(source)
    excluded = _docstring_spans(tree)
    effective: set[int] = set()
    ignored_tokens = {
        tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT,
        tokenize.ENCODING, tokenize.ENDMARKER,
    }
    stream = tokenize.generate_tokens(io.StringIO(source).readline)
    for token in stream:
        if token.type in ignored_tokens or token.string.isspace() or not token.string:
            continue
        first_line = token.start[0]
        last_line = token.end[0]
        effective.update(range(first_line, last_line + 1))
    return sum(1 for line in effective if line not in excluded)


def count_javascript_effective_lines(source: str) -> int:
    """Count nonblank JavaScript lines after ignoring line and block comments."""
    code_lines: set[int] = set()
    line_number = 1
    index = 0
    quote: str | None = None
    block_comment = False
    line_has_code = False
    escaped = False
    while index < len(source):
        current = source[index]
        next_char = source[index + 1] if index + 1 < len(source) else ""
        if current == "\n":
            if line_has_code:
                code_lines.add(line_number)
            line_number += 1
            line_has_code = False
            if not block_comment and quote != "`":
                escaped = False
            index += 1
            continue
        if block_comment:
            if current == "*" and next_char == "/":
                block_comment = False
                index += 2
            else:
                index += 1
            continue
        if quote is not None:
            if not current.isspace():
                line_has_code = True
            if escaped:
                escaped = False
            elif current == "\\":
                escaped = True
            elif current == quote:
                quote = None
            index += 1
            continue
        if current == "/" and next_char == "/":
            while index < len(source) and source[index] != "\n":
                index += 1
            continue
        if current == "/" and next_char == "*":
            block_comment = True
            index += 2
            continue
        if current in {"'", '"', "`"}:
            quote = current
            line_has_code = True
            index += 1
            continue
        if not current.isspace():
            line_has_code = True
        index += 1
    if line_has_code:
        code_lines.add(line_number)
    return len(code_lines)


def supported_candidate(path: Path, root: Path) -> bool:
    try:
        relative = path.relative_to(root)
    except ValueError:
        return False
    if not relative.parts or relative.parts[0] not in SOURCE_ROOTS:
        return False
    if any(part in EXCLUDED_PARTS for part in relative.parts):
        return False
    if relative.parts[0] in PYTHON_ROOTS:
        return path.suffix.lower() == ".py"
    return relative.parts[0] == "web" and path.suffix.lower() in WEB_EXTENSIONS


def effective_line_count(path: Path, root: Path) -> tuple[int | None, str | None]:
    """Return effective physical LOC, or a diagnostic if the file cannot be counted."""
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        return None, f"read error: {error.__class__.__name__}"
    try:
        relative = path.relative_to(root)
        if relative.parts[0] in PYTHON_ROOTS:
            return count_python_effective_lines(source), None
        return count_javascript_effective_lines(source), None
    except (SyntaxError, tokenize.TokenError, IndentationError) as error:
        return None, f"parse error: {error.__class__.__name__}"


def audit_project(root: Path, minimum_files: int = MINIMUM_FILES,
                  minimum_lines: int = MINIMUM_EFFECTIVE_LINES) -> dict[str, Any]:
    """Return exact passing and failing file lists for this project tree."""
    normalized_root = root.resolve()
    candidates = sorted(
        (path for path in normalized_root.rglob("*")
         if path.is_file() and supported_candidate(path, normalized_root)),
        key=lambda item: item.as_posix().lower(),
    )
    passing: list[dict[str, Any]] = []
    failing: list[dict[str, Any]] = []
    total_lines = 0
    for path in candidates:
        lines, error = effective_line_count(path, normalized_root)
        entry = {
            "path": path.relative_to(normalized_root).as_posix(),
            "effective_lines": lines,
            "status": "PASS" if lines is not None and lines >= minimum_lines else "BELOW_LIMIT",
            "diagnostic": error,
        }
        if entry["status"] == "PASS":
            passing.append(entry)
            total_lines += int(lines or 0)
        else:
            failing.append(entry)
    file_limit_met = len(passing) >= minimum_files
    each_file_limit_met = not failing
    return {
        "root": str(normalized_root),
        "minimum_files": minimum_files,
        "minimum_effective_lines_per_file": minimum_lines,
        "candidate_file_count": len(candidates),
        "passing_file_count": len(passing),
        "passing_effective_line_total": total_lines,
        "failing_file_count": len(failing),
        "file_count_limit_met": file_limit_met,
        "each_file_limit_met": each_file_limit_met,
        "scale_requirement_met": file_limit_met and each_file_limit_met,
        "counted_files": passing,
        "below_limit_files": failing,
    }


def _parser() -> argparse.ArgumentParser:
    default_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description="List all first-party Python/JavaScript code and tests that pass both scale limits."
    )
    parser.add_argument("--root", type=Path, default=default_root, help="Project directory to audit")
    parser.add_argument("--minimum-files", type=int, default=MINIMUM_FILES)
    parser.add_argument("--minimum-lines", type=int, default=MINIMUM_EFFECTIVE_LINES)
    parser.add_argument("--json", action="store_true", help="Print the full machine-readable inventory")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    result = audit_project(args.root, args.minimum_files, args.minimum_lines)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"Project: {result['root']}")
        print(f"Requirement: >= {args.minimum_files} files and >= {args.minimum_lines} effective lines in each")
        print(f"Candidates: {result['candidate_file_count']}; passing: {result['passing_file_count']}; "
              f"below limit: {result['failing_file_count']}")
        print(f"Passing effective lines: {result['passing_effective_line_total']}")
        print(f"Scale requirement met: {'YES' if result['scale_requirement_met'] else 'NO'}")
        print("\nCOUNTED FILES")
        for entry in result["counted_files"]:
            print(f"PASS {entry['effective_lines']:>5} {entry['path']}")
        print("\nFILES BELOW THE PER-FILE LIMIT")
        for entry in result["below_limit_files"]:
            loc = str(entry["effective_lines"]) if entry["effective_lines"] is not None else "parse/read error"
            detail = f" ({entry['diagnostic']})" if entry["diagnostic"] else ""
            print(f"SHORT {loc:>5} {entry['path']}{detail}")
    return 0 if result["scale_requirement_met"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
