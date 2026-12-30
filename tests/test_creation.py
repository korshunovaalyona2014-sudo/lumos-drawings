"""Exercise the actual authoring path, including a coordinated revision."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from studio import ORDER, SHEETS, create

FONTS = [Path('C:/Windows/Fonts/arial.ttf'),
         Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
         Path('/System/Library/Fonts/Supplemental/Arial.ttf')]


class Creation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name) / 'issue'
        self.data = json.loads((ROOT / 'examples/studio.json').read_text(encoding='utf-8'))
        self.font = next((p for p in FONTS if p.is_file()), None)

    def test_issue(self):
        with pdfplumber.open(ROOT / 'examples/studio.pdf') as pdf:
            self.assertEqual(len(pdf.pages), 17)
            self.assertEqual(len(pdf.pages[0].annots), 17)
            for p, idx in zip(pdf.pages, ORDER):
                self.assertAlmostEqual(p.width * 25.4 / 72, 420, places=2)
                self.assertIn(SHEETS[idx][0], p.extract_text())
                self.assertTrue(all(c['x0'] > 0 and c['x1'] < p.width and
                                    c['top'] > 0 and c['bottom'] < p.height for c in p.chars))
            schedule = pdf.pages[-1].extract_text()
            for item in ('34.33', '24.70', '2300 × 100', '6 шт.'):
                self.assertIn(item, schedule)

    def test_revision(self):
        if not self.font:
            self.skipTest("Install DejaVu Sans or Arial")
        self.data['partition'][1] = 2200
        self.data['lights'].pop()
        create(self.data, self.dest, self.font, self.font)
        self.assertEqual(len(list(self.dest.glob('*.svg'))), len(ORDER))
        for code, name, scale in SHEETS:
            doc = ET.parse(self.dest / (code+'.svg'))
            self.assertIn(name, list(doc.getroot().itertext()))
        with pdfplumber.open(self.dest / 'album.pdf') as pdf:
            self.assertIn("2200", list(ET.parse(self.dest / "A-03.svg").getroot().itertext()))
            self.assertIn("34.34", pdf.pages[6].extract_text())
            self.assertIn("24.60", pdf.pages[7].extract_text())
            self.assertIn("5 светильников", pdf.pages[9].extract_text())
            for value in ("34.34", "24.60", "2200 × 100", "5 шт."):
                self.assertIn(value, pdf.pages[-1].extract_text())

    def test_existing_directory_untouched(self):
        self.dest.mkdir()
        with self.assertRaises(FileExistsError):
            create(self.data, self.dest, self.font, self.font)

    def test_conflicts(self):
        for key, value in [('lights', [[-5,0]]), ('partition', [6800,1500,100]),
                           ('windows', [[200,1400],[900,1400]]), ('switch', [1500,0])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                create(dict(self.data, **{key:value}), self.dest, self.font, self.font)
            self.assertFalse(self.dest.exists())
