"""Integration tests for the lazy 969-profile underwriting rules catalog."""

from __future__ import annotations

import unittest

from insurance_core.underwriting_profiles import (
    evaluate_product_profile,
    evaluate_profile_many,
    list_profiles,
    profile_for_product,
    profile_metadata,
)
from tests.support import ApplicationCase


class UnderwritingProfileCatalogTests(ApplicationCase, unittest.TestCase):
    def test_api_reports_catalog_version_family_count_and_synthetic_notice(self) -> None:
        status, metadata, replayed = self.call("GET", "/api/rules/profiles/meta")
        self.assertEqual(status, 200)
        self.assertFalse(replayed)
        self.assertEqual(metadata["count"], 969)
        self.assertEqual(metadata["factor_count_per_profile"], 101)
        self.assertTrue(metadata["synthetic_only"])
        status, rules, _ = self.call("GET", "/api/rules/underwriting", token="underwriter-demo")
        self.assertEqual(rules["profile_rule_version"], "synthetic-profile-bundle-2026.1")
        self.assertEqual(rules["profile_catalog"]["count"], metadata["count"])
        self.assertEqual(len(rules["profile_families"]), 9)
        self.assertIn("not a production", rules["notice"])

    def test_catalog_paginates_profiles_and_filters_families(self) -> None:
        status, page, _ = self.call("GET", "/api/rules/profiles?limit=3&offset=4")
        self.assertEqual(status, 200)
        self.assertEqual(page["total"], 969)
        self.assertEqual(page["offset"], 4)
        self.assertEqual(len(page["profiles"]), 3)
        self.assertEqual(page["next_offset"], 7)
        self.assertEqual(len({item["profile_id"] for item in page["profiles"]}), 3)
        family = page["profiles"][0]["family"]
        filtered = list_profiles(offset=0, limit=20, family=family)
        self.assertTrue(filtered["profiles"])
        self.assertTrue(all(item["family"] == family for item in filtered["profiles"]))
        self.assertLessEqual(filtered["total"], 969)

    def test_profile_detail_loads_one_module_and_describes_its_factor_schema(self) -> None:
        status, profile, _ = self.call("GET", "/api/rules/profiles/UP-0001")
        self.assertEqual(status, 200)
        self.assertEqual(profile["profile_id"], "UP-0001")
        self.assertEqual(profile["factor_count"], 101)
        self.assertEqual(len(profile["fields"]), 107)
        self.assertEqual(profile["implementation"], "profile_0001")
        self.assertFalse(profile["production_rule"])

    def test_evaluation_returns_101_bounded_factors_and_rule_version(self) -> None:
        payload = self.profile_payload(risk_score=37, insured_value=125000, deductible=1000)
        status, result, _ = self.call("POST", "/api/rules/profiles/UP-0001/evaluate", payload)
        self.assertEqual(status, 200)
        self.assertEqual(result["factor_count"], 101)
        self.assertEqual(len(result["factors"]), 101)
        self.assertEqual(result["rule_version"], "synthetic-profile-bundle-2026.1")
        self.assertGreaterEqual(result["rating_multiplier"], 0.75)
        self.assertLessEqual(result["rating_multiplier"], 1.35)
        self.assertEqual(result["input_fields_provided"], [
            "deductible", "insured_value", "property_age", "risk_score", "roof_age"
        ])
        self.assertTrue(all(item["profile_id"] == "UP-0001" for item in result["factors"]))
        self.assertTrue(all(item["field"] for item in result["factors"]))

    def test_unknown_input_fields_and_non_numeric_values_are_rejected(self) -> None:
        self.must_fail(422, lambda: self.call(
            "POST", "/api/rules/profiles/UP-0001/evaluate", {"unknown": 10}
        ))
        self.must_fail(422, lambda: self.call(
            "POST", "/api/rules/profiles/UP-0001/evaluate", {"risk_score": "high"}
        ))
        self.must_fail(422, lambda: self.call(
            "POST", "/api/rules/profiles/UP-0001/evaluate", {"risk_score": float("inf")}
        ))

    def test_unknown_profile_and_invalid_pagination_return_controlled_errors(self) -> None:
        self.must_fail(404, lambda: self.call("GET", "/api/rules/profiles/UP-9999"))
        self.must_fail(422, lambda: self.call("GET", "/api/rules/profiles?limit=101"))
        self.must_fail(422, lambda: self.call("GET", "/api/rules/profiles?offset=-1"))
        self.must_fail(422, lambda: self.call("GET", "/api/rules/profiles?family=unknown"))

    def test_customer_support_cannot_inspect_underwriting_profile_rules(self) -> None:
        self.must_fail(403, lambda: self.call("GET", "/api/rules/profiles/meta", token="support-demo"))
        self.must_fail(403, lambda: self.call(
            "POST", "/api/rules/profiles/UP-0001/evaluate", {"risk_score": 25}, token="support-demo"
        ))

    def test_product_selection_is_stable_and_evaluation_is_repeatable(self) -> None:
        first_id = profile_for_product("home-basic")
        self.assertEqual(first_id, profile_for_product("HOME-BASIC"))
        first = evaluate_product_profile("home-basic", {"risk_score": 25})
        second = evaluate_product_profile("home-basic", {"risk_score": 25})
        self.assertEqual(first["profile_id"], first_id)
        self.assertEqual(first["rating_multiplier"], second["rating_multiplier"])
        self.assertEqual(first["factors"], second["factors"])

    def test_bounded_profile_comparison_rejects_duplicates_and_large_batches(self) -> None:
        result = evaluate_profile_many(["UP-0001", "UP-0002"], {"risk_score": 22})
        self.assertEqual(len(result), 2)
        self.assertEqual([item["factor_count"] for item in result], [101, 101])
        with self.assertRaises(ValueError):
            evaluate_profile_many(["UP-0001", "UP-0001"], {})
        with self.assertRaises(ValueError):
            evaluate_profile_many([f"UP-{number:04d}" for number in range(1, 22)], {})

    def test_profile_metadata_is_consistent_across_python_and_api(self) -> None:
        direct = profile_metadata()
        _, remote, _ = self.call("GET", "/api/rules/profiles/meta")
        self.assertEqual(direct, remote)
        self.assertEqual(direct["identifier_pattern"], "UP-0001 through UP-0969")
        self.assertTrue(direct["synthetic_only"])


if __name__ == "__main__":
    unittest.main()
