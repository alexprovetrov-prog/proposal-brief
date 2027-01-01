import unittest
from datetime import date
from invoice_reconcile import reconcile, safe_csv

def inv(k, amount="100.00", due="2027-01-10", created="2027-01-01"):
    return dict(invoice_id=k, amount=amount, issued_date=created, due_date=due)

def pay(p, k, amount, when="2027-01-08"):
    return dict(payment_id=p, invoice_id=k, amount=amount, payment_date=when)

class ReconcileTests(unittest.TestCase):
    day = date(2027, 1, 20)
    def test_partial_duplicate_and_overdue(self):
        p = pay("P1", "A", "42.50")
        rows, issues = reconcile([inv("A"), inv("A")], [p, p], self.day)
        self.assertEqual(rows[0]["outstanding"], "57.50")
        self.assertEqual(rows[0]["overdue_days"], 10)
        self.assertEqual(rows[0]["status"], "partial")
        self.assertEqual(issues, [("duplicate_invoice","A"), ("duplicate_payment","P1")])
    def test_future_cutoff(self):
        rows, _ = reconcile([inv("A"), inv("B", due="2027-02-02", created="2027-02-01")],
                            [pay("P1","A","100.00","2027-01-21")], self.day)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["status"],"unpaid")
    def test_overpay(self):
        rows, _ = reconcile([inv("A")],[pay("P1","A","120")],self.day)
        self.assertEqual(rows[0]["overpaid"],"20.00")
        self.assertEqual(rows[0]["overdue_days"],0)
    def test_exact_decimal_payment(self):
        rows, _ = reconcile([inv("A","0.30")],[pay("P1","A","0.10"),pay("P2","A","0.20")],self.day)
        self.assertEqual(rows[0]["status"],"paid")
        self.assertEqual(rows[0]["outstanding"],"0.00")
    def test_duplicate_conflicts(self):
        with self.assertRaises(ValueError): reconcile([inv("A"), inv("A","101")],[],self.day)
        with self.assertRaises(ValueError): reconcile([inv("A")],[pay("P1","A","20"),pay("P1","A","30")],self.day)
    def test_unknown(self):
        _, issues = reconcile([inv("A")],[pay("P1","B","30")],self.day)
        self.assertEqual(issues,[("unknown_invoice","P1")])
    def test_invalid(self):
        for value in ("NaN", "0", "-5", "1.001"):
            with self.assertRaises(ValueError): reconcile([inv("A",value)],[],self.day)
    def test_due_today(self):
        rows, _ = reconcile([inv("A",due="2027-01-20")],[],self.day)
        self.assertEqual(rows[0]["overdue_days"],0)
    def test_formula(self):
        self.assertEqual(safe_csv("=1+1"),"'=1+1")

if __name__ == "__main__":
    unittest.main()
