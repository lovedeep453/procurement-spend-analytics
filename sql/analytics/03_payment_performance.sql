SELECT
    VendorNumber,
    MAX(VendorName) AS vendor_name,
    COUNT(*) AS invoice_records,
    ROUND(SUM(Dollars), 2) AS invoice_value,
    ROUND(SUM(Freight), 2) AS freight_cost,

    ROUND(
        100.0 * SUM(Freight) /
        NULLIF(SUM(Dollars), 0), 2
    ) AS freight_pct,

    ROUND(
        AVG(
            CASE WHEN PayDate >= InvoiceDate
            THEN JULIANDAY(PayDate) -
                 JULIANDAY(InvoiceDate)
            END
        ), 2
    ) AS avg_payment_days

FROM vendor_invoices
GROUP BY VendorNumber
ORDER BY invoice_value DESC;