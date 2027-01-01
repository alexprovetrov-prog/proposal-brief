"""Offline CSV invoice/payment reconciliation (single currency)."""
import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

CENT = Decimal("0.01")

def amount(value):
    try:
        d = Decimal(value.strip())
        if not d.is_finite() or d <= 0 or d.quantize(CENT) != d:
            raise ValueError()
        return d.quantize(CENT)
    except (AttributeError, InvalidOperation, ValueError):
        raise ValueError(f"Expected positive amount with at most 2 decimals: {value!r}")

def field(row, key):
    value = row.get(key)
    if value is None or not value.strip():
        raise ValueError(f"Missing field: {key}")
    return value.strip()

def parse_day(row, key):
    try:
        return date.fromisoformat(field(row, key))
    except ValueError as exc:
        raise ValueError(f"Invalid date in {key}; expected YYYY-MM-DD") from exc

def reconcile(invoices, payments, as_of):
    issued = {}
    issues = []
    for r in invoices:
        k = field(r, "invoice_id")
        value = (parse_day(r, "issued_date"), parse_day(r, "due_date"), amount(field(r, "amount")))
        if value[1] < value[0]:
            raise ValueError(f"Due date before issue date: {k}")
        if k in issued:
            if issued[k] != value:
                raise ValueError(f"Conflicting duplicate invoice: {k}")
            issues.append(("duplicate_invoice", k))
            continue
        issued[k] = value

    seen = {}
    paid = {}
    for r in payments:
        p = field(r, "payment_id")
        k = field(r, "invoice_id")
        when = parse_day(r, "payment_date")
        value = (k, when, amount(field(r, "amount")))
        if p in seen:
            if seen[p] != value:
                raise ValueError(f"Conflicting duplicate payment: {p}")
            issues.append(("duplicate_payment", p))
            continue
        seen[p] = value
        if when > as_of:
            continue
        if k not in issued:
            issues.append(("unknown_invoice", p))
            continue
        if issued[k][0] > as_of:
            issues.append(("invoice_not_yet_issued", p))
            continue
        if when < issued[k][0]:
            issues.append(("payment_before_issue", p))
        paid[k] = paid.get(k, Decimal("0.00")) + value[2]
    
    rows = []
    for k, (created, due, billed) in sorted(issued.items()):
        if created > as_of:
            continue
        received = paid.get(k, Decimal("0.00"))
        outstanding = max(billed - received, Decimal("0.00"))
        excess = max(received - billed, Decimal("0.00"))
        status = "overpaid" if excess else "paid" if not outstanding else "partial" if received else "unpaid"
        overdue = (as_of - due).days if outstanding and as_of > due else 0
        rows.append({"invoice_id": k, "due_date": due.isoformat(),
                     "billed": f"{billed:.2f}", "paid": f"{received:.2f}",
                     "outstanding": f"{outstanding:.2f}", "overpaid": f"{excess:.2f}",
                     "status": status, "overdue_days": overdue})
    return rows, issues

def read_csv(path, required):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames) or not required <= set(reader.fieldnames):
            raise ValueError(f"Invalid CSV header in {path}; required: {', '.join(sorted(required))}")
        return list(reader)

def safe_csv(value):
    # Prevent spreadsheet formula evaluation in exported untrusted IDs.
    return "'" + value if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")) else value

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("invoices", type=Path)
    parser.add_argument("payments", type=Path)
    parser.add_argument("--as-of", required=True, type=date.fromisoformat)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        invoices = read_csv(args.invoices, {"invoice_id", "issued_date", "due_date", "amount"})
        payments = read_csv(args.payments, {"payment_id", "invoice_id", "payment_date", "amount"})
        rows, issues = reconcile(invoices, payments, args.as_of)
        cols = ["invoice_id", "due_date", "billed", "paid", "outstanding", "overpaid", "status", "overdue_days"]
        with args.output.open("x", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=cols)
            writer.writeheader()
            writer.writerows({k: safe_csv(v) for k, v in row.items()} for row in rows)
        print(f"Invoices: {len(rows)}. Issues: {len(issues)}")
        for kind, key in issues:
            print(f"{kind}: {key!r}")
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))

if __name__ == "__main__":
    main()
