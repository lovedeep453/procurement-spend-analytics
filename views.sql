DROP VIEW IF EXISTS spend;
CREATE VIEW spend AS SELECT i.*, p.order_date,p.supplier_id,p.department_id,s.supplier_name,d.department_name,r.category,i.quantity*i.unit_price AS amount FROM purchase_order_items i JOIN purchase_orders p USING(po_id) JOIN suppliers s USING(supplier_id) JOIN departments d USING(department_id) JOIN products r USING(product_id);
DROP VIEW IF EXISTS payable;
CREATE VIEW payable AS SELECT i.*,p.department_id,p.supplier_id,COALESCE(x.paid,0) AS paid,i.invoice_amount-COALESCE(x.paid,0) AS outstanding FROM invoices i JOIN purchase_orders p USING(po_id) LEFT JOIN (SELECT invoice_id,SUM(payment_amount) paid FROM payments GROUP BY invoice_id) x USING(invoice_id);
