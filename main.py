"""Generate an editable, local DOCX proposal brief from JSON."""
import argparse
import json
from pathlib import Path

def build(data, dest):
    from docx import Document
    if not data.get("title") or not data.get("scope"):
        raise ValueError("title and scope are required")
    doc = Document()
    doc.add_heading(str(data["title"]), 0)
    doc.add_paragraph("Черновик для согласования")
    for key, label in [("context", "Контекст"), ("scope", "Объём работ"),
                       ("acceptance", "Критерии приёмки"), ("terms", "Условия")]:
        value = data.get(key)
        if not value:
            continue
        doc.add_heading(label, level=1)
        if isinstance(value, list):
            for entry in value:
                doc.add_paragraph(str(entry), style="List Bullet")
        else:
            doc.add_paragraph(str(value))
    with open(dest, "xb") as f:
        doc.save(f)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    try:
        build(json.loads(a.input.read_text(encoding="utf-8")), a.output)
        print(a.output)
    except (ValueError, OSError, TypeError, KeyError, ImportError) as exc:
        p.error(str(exc))
if __name__ == "__main__":
    main()
