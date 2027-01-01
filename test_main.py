import unittest
import tempfile
from pathlib import Path
from main import build
from docx import Document
class TestBrief(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.docx"
            build({"title":"Demo","scope":["A","B"],"acceptance":["Done"]},p)
            text="\n".join(p.text for p in Document(p).paragraphs)
            self.assertIn("Demo",text)
            self.assertIn("Done",text)
            with self.assertRaises(FileExistsError): build({"title":"Demo","scope":["A"]},p)
    def test_invalid(self):
        with self.assertRaises(ValueError): build({"title":"Demo"},"unused")
    def test_pricing(self):
        from main import priced_items
        from decimal import Decimal
        rows = priced_items([{"name":"A","quantity":3,"unit_price":"1.235"}])
        self.assertEqual(rows[0][3], Decimal("3.71"))
        with self.assertRaises(ValueError):
            priced_items([{"name":"A","quantity":1,"unit_price":"NaN"}])
if __name__=="__main__": unittest.main()
