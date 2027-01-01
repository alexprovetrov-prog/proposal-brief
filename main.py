"""Generate an editable, local DOCX proposal brief from JSON."""
import argparse
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

def priced_items(items):
    if not isinstance(items, list):
        raise ValueError("items must be a list")
    result = []
    for item in items:
        try:
            name = str(item["name"]).strip()
            qty = Decimal(str(item["quantity"]))
            price = Decimal(str(item["unit_price"]))
            if not name or not qty.is_finite() or not price.is_finite() or qty <= 0 or price < 0:
                raise ValueError("Invalid item quantity or price")
            total = (qty * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        except (KeyError, TypeError, InvalidOperation) as exc:
            raise ValueError("Invalid priced item") from exc
        result.append((name, qty, price, total))
    return result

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
    items = priced_items(data.get("items", []))
    if items:
        currency = data.get("currency", "RUB")
        if not isinstance(currency, str) or len(currency) != 3 or not currency.isascii() or not currency.isalpha() or not currency.isupper():
            raise ValueError("currency must be a three-letter uppercase code")
        doc.add_heading("Расчёт стоимости", level=1)
        table = doc.add_table(rows=1, cols=4)
        table.style = "Table Grid"
        for cell, label in zip(table.rows[0].cells, ["Позиция", "Количество", "Цена", "Сумма"]):
            cell.text = label
        for name, qty, price, total in items:
            for cell, value in zip(table.add_row().cells, [name, str(qty), str(price), f"{total:.2f}"]):
                cell.text = value
        total = sum((row[3] for row in items), Decimal("0.00"))
        doc.add_paragraph(f"Итого: {total:.2f} {currency}")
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
