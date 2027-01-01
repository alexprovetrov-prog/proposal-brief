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
if __name__=="__main__": unittest.main()
