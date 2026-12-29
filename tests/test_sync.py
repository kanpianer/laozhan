import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from sync_source import build, clean_name, is_verified  # noqa: E402
from validate_data import validate  # noqa: E402

TODAY = date(2026, 12, 29)
SOURCE = {
    "old": {"title": "老站", "target": "/#old", "category": "noble"},
    "aaa": {"title": "!甲机场", "target": "https://a.example/register?code=1", "category": "noble"},
    "bbb": {"title": "乙机场", "target": "https://b.example/", "category": "noble"},
    "ccc": {"title": "丙 VPS", "target": "https://c.example/", "category": "vps"},
}
DETAILS = {
    "aaa": {
        "foundedYear": 2019,
        "yearsVerified": True,
        "foundedEvidence": [{"claim": "2019 开业", "url": "https://a.example/about"}],
        "packages": [
            {
                "name": "基础",
                "cycles": [
                    {"months": 3, "price": 90, "currency": "CNY", "priceCNY": 90,
                     "trafficGB": 100, "trafficScope": "monthly"}
                ],
            }
        ],
    },
    "bbb": {"foundedYear": 2024, "yearsVerified": False, "pendingReason": "未满 4 年"},
}


class SyncTest(unittest.TestCase):
    def test_clean_name_strips_markers(self):
        self.assertEqual(clean_name("!GLaDOS"), "GLaDOS")
        self.assertEqual(clean_name("#白月光"), "白月光")

    def test_verified_requires_more_than_four_years(self):
        self.assertTrue(is_verified({"foundedYear": 2021, "yearsVerified": True}, TODAY))
        self.assertFalse(is_verified({"foundedYear": 2022, "yearsVerified": True}, TODAY))
        self.assertFalse(is_verified({"foundedYear": 2019, "yearsVerified": False}, TODAY))

    def test_build_publishes_only_verified_noble(self):
        payload, pending = build(SOURCE, DETAILS, TODAY)
        self.assertEqual([s["slug"] for s in payload["sites"]], ["aaa"])
        self.assertEqual(payload["sites"][0]["name"], "甲机场")
        self.assertEqual([p["slug"] for p in pending], ["bbb"])

    def test_validate_accepts_good_details(self):
        self.assertEqual(validate(DETAILS, TODAY), [])

    def test_validate_rejects_missing_cny_price(self):
        bad = {"x": {"packages": [{"name": "P", "cycles": [
            {"months": 1, "price": 5, "currency": "USD", "trafficGB": 10,
             "trafficScope": "monthly"}]}]}}
        self.assertTrue(any("priceCNY" in e for e in validate(bad, TODAY)))


if __name__ == "__main__":
    unittest.main()


class ReviewFixTest(unittest.TestCase):
    def test_founded_date_boundary(self):
        detail = {"foundedYear": 2022, "foundedDate": "2022-10-03", "yearsVerified": True}
        self.assertTrue(is_verified(detail, TODAY))
        detail["foundedDate"] = "2023-01-01"
        self.assertFalse(is_verified(detail, TODAY))

    def test_new_slug_goes_pending(self):
        source = {"new": {"title": "新站", "target": "https://n.example/", "category": "noble"}}
        payload, pending = build(source, {}, TODAY)
        self.assertEqual(payload["sites"], [])
        self.assertEqual([p["slug"] for p in pending], ["new"])

    def test_validator_rejects_bool_price_and_missing_fx(self):
        bad = {"x": {"yearsVerified": False, "packages": [{"name": "P", "cycles": [
            {"months": 1, "price": 5, "currency": "USD", "priceCNY": True,
             "trafficGB": -1, "trafficScope": "monthly"}]}]}}
        errors = validate(bad, TODAY)
        self.assertTrue(any("priceCNY" in e for e in errors))
        self.assertTrue(any("fxRate" in e for e in errors))
        self.assertTrue(any("trafficGB" in e for e in errors))
