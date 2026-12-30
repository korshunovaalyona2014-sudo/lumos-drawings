"""Regression cases for the bilingual C-01 fixture and profile validation."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "examples"))
from audit_pdf import audit, config
from make_demo import build_pdf


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.dir = ROOT / "examples"
        self.spec = json.loads((self.dir / "cabinet.json").read_text(encoding="utf-8"))
        self.fixed = self.dir / "after.pdf"

    def test_equal_sum_wrong_bays_and_graphics(self):
        report = audit(self.dir / "before.pdf", self.spec)
        self.assertCountEqual([e["code"] for e in report["issues"]],
                              ["wrong_intervals", "missing_tick", "line_gap", "text_mismatch"])
        evidence = {e["code"]: e["evidence"] for e in report["issues"]}
        self.assertEqual(evidence["missing_tick"], [174])
        self.assertEqual(evidence["line_gap"], [(145, 155)])
        self.assertEqual(evidence["text_mismatch"]["actual"], "A-03")
        self.assertEqual(report["rows"][0]["printed"], [600, 650, 550])

    def test_after(self):
        report = audit(self.fixed, self.spec)
        self.assertEqual(report["issues"], [])
        self.assertEqual(len(report["rows"]), 10)
        self.assertTrue(report["manual_review_required"])
        self.assertEqual(report["rows"][8]["printed"], [100, 500, 500, 500, 500])

    def test_preflight_has_no_dimension_coverage(self):
        report = audit(self.dir / "before.pdf")
        self.assertEqual(report["rows"], [])
        self.assertEqual(report["mode"], "preflight")

    def test_page_count_and_size(self):
        report = audit(self.fixed, {"pages": 3, "size": [297, 420]})
        self.assertEqual([e["code"] for e in report["issues"]],
                         ["page_count", "page_size", "page_size"])

    def test_margin(self):
        result = audit(self.fixed, {"pages": 2, "margin": 18})
        self.assertTrue(any(e["code"] == "text_margin" for e in result["issues"]))

    def test_no_silent_pass_for_blank(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "blank.pdf"
            f.write_bytes(build_pdf(blank=True))
            self.assertCountEqual([x["code"] for x in audit(f)["issues"]],
                                  ["no_text", "no_lines"])

    def test_missing_labels(self):
        self.spec["rows"][0]["band"] = [5.5, 6]
        self.assertIn("unreadable_value", [e["code"] for e in audit(self.fixed, self.spec)["issues"]])

    def test_bad_profile(self):
        for key, value in [("total", 1799), ("scale", 0), ("ticks", "false"),
                           ("axis", "x"), ("page", 3), ("page", True), ("typo", 1)]:
            with self.subTest(key=key):
                row = {**self.spec["rows"][0], key: value}
                with self.assertRaises(ValueError):
                    config({"pages": 2, "rows": [row]})

    def test_outside_box(self):
        self.spec["texts"][0]["box"] = [-5, 2, 20, 20]
        with self.assertRaises(ValueError):
            audit(self.fixed, self.spec)
