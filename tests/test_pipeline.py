import json
import sqlite3
import pytest
from pipeline import build
from analytics import QUERIES
from statistics_analysis import compare

@pytest.fixture(scope="module")
def warehouse(tmp_path_factory):
    path=tmp_path_factory.mktemp("warehouse")/"test.db"
    counts=build(path)
    return path,counts

def test_counts(warehouse):
    path,counts=warehouse
    assert counts["purchase_order_items"]==50000
    assert sum(counts.values())==108710
    assert json.loads(path.with_suffix(".audit.json").read_text())["duplicate_rows_removed"]==250

def test_sql_workflows(warehouse):
    with sqlite3.connect(warehouse[0]) as db:
        assert len(QUERIES)==12
        for name,q in QUERIES.items():
            assert db.execute(q).fetchall(),name

def test_reconcile(warehouse):
    with sqlite3.connect(warehouse[0]) as db:
        assert db.execute("SELECT SUM(amount) FROM spend").fetchone()==db.execute("SELECT SUM(invoice_amount) FROM invoices").fetchone()
        assert db.execute("PRAGMA foreign_key_check").fetchall()==[]
        assert db.execute("SELECT COUNT(*) FROM payable WHERE outstanding<0").fetchone()[0]==0
        assert db.execute("SELECT SUM(invoice_amount-paid-outstanding) FROM payable").fetchone()[0]==0

def test_constraints(warehouse):
    with sqlite3.connect(warehouse[0]) as db:
        db.execute("PRAGMA foreign_keys=ON")
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("INSERT INTO payments VALUES(99999,99999,100,'2025-01-01')")

def test_statistics(warehouse):
    stats=compare(warehouse[0])
    assert stats["contracted_suppliers"]+stats["other_suppliers"]==200
    assert stats["ci_95"][0]<stats["difference"]<stats["ci_95"][1]
    assert 0<=stats["p_value"]<=1
