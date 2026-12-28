"""Behavioral tests for the reproducible source-file scale auditor."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.audit_scale import (
    audit_project,
    count_javascript_effective_lines,
    count_python_effective_lines,
)


class ScaleAuditTests(unittest.TestCase):
    def test_python_count_ignores_blank_comment_and_docstring_lines(self) -> None:
        source = '"""A module description that is not executable work.\n'
        source += "This second docstring line is excluded too.\n" + '"""\n'
        source += "# lead comment\n\nvalue = 1  # meaningful assignment\n"
        self.assertEqual(count_python_effective_lines(source), 1)

    def test_multiline_python_data_remains_countable_code(self) -> None:
        source = "SCHEMA = '''\nCREATE TABLE items (\n  id INTEGER PRIMARY KEY,\n  label TEXT NOT NULL\n);\n'''\n"
        source += "def lookup(value):\n    return value\n"
        self.assertEqual(count_python_effective_lines(source), 8)

    def test_javascript_comment_scanner_ignores_comment_only_and_block_lines(self) -> None:
        source = "// leading comment\nconst label = 'value // remains text';\n"
        source += "/* hidden\n * multiline\n */\nconst result = `a template`;\n"
        self.assertEqual(count_javascript_effective_lines(source), 2)

    def test_audit_lists_exact_passing_and_short_files(self) -> None:
        with tempfile.TemporaryDirectory(prefix="insurance-audit-") as temporary:
            root = Path(temporary)
            source_dir = root / "insurance_core"
            test_dir = root / "tests"
            generated_dir = root / "generated"
            source_dir.mkdir()
            test_dir.mkdir()
            generated_dir.mkdir()
            long_source = "\n".join(f"value_{index} = {index}" for index in range(101)) + "\n"
            (source_dir / "substantive.py").write_text(long_source, encoding="utf-8")
            short_source = "\n".join(f"item_{index} = {index}" for index in range(100)) + "\n"
            (test_dir / "short_test.py").write_text(short_source, encoding="utf-8")
            (generated_dir / "ignored.py").write_text(long_source, encoding="utf-8")
            result = audit_project(root, minimum_files=1, minimum_lines=101)
            self.assertEqual(result["candidate_file_count"], 2)
            self.assertEqual(result["passing_file_count"], 1)
            self.assertEqual(result["failing_file_count"], 1)
            self.assertEqual(result["counted_files"][0]["path"], "insurance_core/substantive.py")
            self.assertEqual(result["counted_files"][0]["effective_lines"], 101)
            self.assertEqual(result["below_limit_files"][0]["path"], "tests/short_test.py")
            self.assertFalse(result["scale_requirement_met"])

    def test_real_project_inventory_contains_auditor_and_meets_requested_threshold(self) -> None:
        project_root = Path(__file__).resolve().parents[1]
        result = audit_project(project_root)
        self.assertGreaterEqual(result["candidate_file_count"], 1001)
        self.assertTrue(any(item["path"] == "tools/audit_scale.py" for item in result["counted_files"]))
        self.assertEqual(result["failing_file_count"], 0)
        self.assertTrue(result["scale_requirement_met"])
        self.assertEqual(result["minimum_files"], 1001)
        self.assertEqual(result["minimum_effective_lines_per_file"], 101)

    def test_audit_ignores_runtime_caches_vendor_generated_and_non_source_roots(self) -> None:
        with tempfile.TemporaryDirectory(prefix="insurance-audit-exclusions-") as temporary:
            root = Path(temporary)
            accepted = root / "insurance_core"
            accepted.mkdir()
            source = "\n".join(f"value_{index} = {index}" for index in range(101)) + "\n"
            (accepted / "accepted.py").write_text(source, encoding="utf-8")
            ignored_names = ("__pycache__", "vendor", "generated", "build", "dist", "node_modules", "var")
            for name in ignored_names:
                excluded = accepted / name
                excluded.mkdir()
                (excluded / "ignored.py").write_text(source, encoding="utf-8")
            documentation = root / "docs"
            documentation.mkdir()
            (documentation / "not_counted.py").write_text(source, encoding="utf-8")
            assets = root / "web"
            assets.mkdir()
            (assets / "styles.css").write_text(source, encoding="utf-8")
            result = audit_project(root, minimum_files=1)
            self.assertEqual(result["candidate_file_count"], 1)
            self.assertEqual(result["counted_files"][0]["path"], "insurance_core/accepted.py")
            self.assertEqual(result["passing_file_count"], 1)
            self.assertEqual(result["failing_file_count"], 0)

    def test_audit_reports_python_parse_errors_as_short_candidates(self) -> None:
        with tempfile.TemporaryDirectory(prefix="insurance-audit-syntax-") as temporary:
            root = Path(temporary)
            source_dir = root / "insurance_core"
            source_dir.mkdir()
            broken = source_dir / "broken.py"
            broken.write_text("def impossible(:\n    return None\n", encoding="utf-8")
            result = audit_project(root, minimum_files=1)
            self.assertEqual(result["candidate_file_count"], 1)
            self.assertEqual(result["passing_file_count"], 0)
            self.assertEqual(result["below_limit_files"][0]["effective_lines"], None)
            self.assertEqual(result["below_limit_files"][0]["diagnostic"], "parse error: SyntaxError")

    def test_python_multiline_literal_lines_remain_countable_code(self) -> None:
        source = 'value = """first line\nsecond line\nthird line"""\n'
        source += "normalized = value.upper()\nresult = len(normalized)\n"
        self.assertEqual(count_python_effective_lines(source), 5)

    def test_audit_reports_unreadable_source_without_counting_it_as_a_pass(self) -> None:
        with tempfile.TemporaryDirectory(prefix="insurance-audit-encoding-") as temporary:
            root = Path(temporary)
            source_dir = root / "insurance_core"
            source_dir.mkdir()
            unreadable = source_dir / "invalid_encoding.py"
            unreadable.write_bytes(b"value = '\xff'\n")
            result = audit_project(root, minimum_files=1)
            self.assertEqual(result["candidate_file_count"], 1)
            self.assertEqual(result["passing_file_count"], 0)
            self.assertEqual(result["failing_file_count"], 1)
            self.assertIsNone(result["below_limit_files"][0]["effective_lines"])
            self.assertEqual(result["below_limit_files"][0]["diagnostic"], "read error: UnicodeDecodeError")
            self.assertFalse(result["file_count_limit_met"])
            self.assertFalse(result["each_file_limit_met"])

    def test_audit_includes_supported_web_scripts_and_orders_paths_case_insensitively(self) -> None:
        with tempfile.TemporaryDirectory(prefix="insurance-audit-order-") as temporary:
            root = Path(temporary)
            source_dir = root / "insurance_core"
            web_dir = root / "web"
            source_dir.mkdir()
            web_dir.mkdir()
            source = "\n".join(f"value_{index} = {index}" for index in range(101)) + "\n"
            (source_dir / "zeta.py").write_text(source, encoding="utf-8")
            javascript = "\n".join(f"const value{index} = {index};" for index in range(101)) + "\n"
            (web_dir / "Alpha.JS").write_text(javascript, encoding="utf-8")
            (web_dir / "ignored.css").write_text("a { color: red; }\n", encoding="utf-8")
            result = audit_project(root, minimum_files=2)
            paths = [item["path"] for item in result["counted_files"]]
            self.assertEqual(paths, ["insurance_core/zeta.py", "web/Alpha.JS"])
            self.assertEqual(result["candidate_file_count"], 2)
            self.assertEqual(result["passing_file_count"], 2)
            self.assertEqual(result["failing_file_count"], 0)
            self.assertTrue(result["each_file_limit_met"])
            self.assertTrue(result["file_count_limit_met"])
            self.assertTrue(result["scale_requirement_met"])


if __name__ == "__main__":
    unittest.main()
