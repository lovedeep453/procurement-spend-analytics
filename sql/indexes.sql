CREATE INDEX IF NOT EXISTS idx_purchase_vendor
ON purchases(VendorNumber);

CREATE INDEX IF NOT EXISTS idx_purchase_po
ON purchases(PONumber);

CREATE INDEX IF NOT EXISTS idx_purchase_date
ON purchases(PODate);

CREATE INDEX IF NOT EXISTS idx_invoice_vendor
ON vendor_invoices(VendorNumber);

CREATE INDEX IF NOT EXISTS idx_invoice_po
ON vendor_invoices(PONumber);