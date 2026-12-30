"""CLI smoke tests using only synthetic inputs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
from make_demo import build_pdf


class ScriptTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.folder = Path(work.name)
        self.pdf = self.folder / "test.pdf"
        self.spec = self.folder / "rows.json"
        self.row = json.loads((ROOT / "examples/rows.json").read_text(encoding="utf-8"))[0]

    def cli(self, expected, script, *args):
        p = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", ROOT / "scripts" / script, *args],
            cwd=self.folder, capture_output=True, encoding="utf-8", timeout=20,
        )
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def check(self, code, **options):
        self.pdf.write_bytes(build_pdf(**options))
        self.spec.write_text(json.dumps([self.row]), encoding="utf-8")
        out = self.cli(code, "check_chains.py", self.pdf, self.spec)
        return json.loads(out)[0] if out else None

    def test_horizontal(self):
        self.assertTrue(self.check(0)["ok"])

    def test_vertical(self):
        self.row.update(axis="V", at=20, start=10, end=90, values=[300, 500], total=800)
        self.assertTrue(self.check(0)["ok"])

    def test_gap_despite_correct_sum(self):
        self.assertEqual(self.check(1, gap=True)["gaps_mm"], [[50, 52]])

    def test_sum(self):
        self.row.update(values=[300, 680])
        self.assertEqual(self.check(1)["sum_minus_total_mm"], -20)

    def test_scale(self):
        self.row.update(scale=20)
        self.assertEqual(self.check(1)["span_minus_expected_paper_mm"], 50)

    def test_wrong_page(self):
        self.row.update(page=2)
        self.check(2)

    def test_blank(self):
        self.check(2, blank=True)

    def test_catalog(self):
        out = self.cli(0, "search_norms.py", "--list", "--doc", "2.307")
        self.assertIn("ГОСТ 2.307", out)

    def test_missing(self):
        self.cli(1, "search_norms.py", "--verify", "--dir", self.folder)

    def test_different_copy(self):
        (self.folder / "GOST-2.307-2011.pdf").write_bytes(build_pdf())
        self.cli(1, "search_norms.py", "--verify", "--dir", self.folder, "--doc", "2.307")

    def test_local_text(self):
        path = self.folder / "пример.TXT"
        path.write_text("Ширина\nПроём   в стене", encoding="utf-8")
        out = self.cli(0, "search_norms.py", "проем в", "--file", path)
        self.assertIn("строка 2", out)

    def test_local_pdf(self):
        self.pdf.write_bytes(build_pdf())
        out = self.cli(0, "search_norms.py", "проем", "--file", self.pdf)
        self.assertIn("Совпадений нет", out)
