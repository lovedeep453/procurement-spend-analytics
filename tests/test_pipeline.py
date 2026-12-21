import sqlite3
from pipeline import build
from analytics import QUERIES
def test_warehouse(tmp_path):
    path=tmp_path/"test.db"
    counts=build(path)
    assert counts["purchase_order_items"]==50000
    assert sum(counts.values())==108710
    with sqlite3.connect(path) as db:
        for q in QUERIES.values(): assert db.execute(q).fetchall()
        assert db.execute("SELECT SUM(amount) FROM spend").fetchone()==db.execute("SELECT SUM(invoice_amount) FROM invoices").fetchone()
