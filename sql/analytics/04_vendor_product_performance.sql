WITH purchase_summary AS (
    SELECT
        VendorNumber,
        Brand,
        MAX(VendorName) AS vendor_name,
        SUM(Quantity) AS purchase_qty,
        SUM(Dollars) AS purchase_spend
    FROM purchases
    WHERE ReceivingDate >= '2024-01-01'
      AND ReceivingDate < '2025-01-01'
    GROUP BY VendorNumber, Brand
),

sales_summary AS (
    SELECT
        VendorNumber,
        Brand,
        MAX(VendorName) AS vendor_name,
        MAX(Description) AS product_name,
        SUM(SalesQuantity) AS sales_qty,
        SUM(SalesDollars) AS revenue
    FROM sales
    WHERE SalesDate >= '2024-01-01'
      AND SalesDate < '2025-01-01'
    GROUP BY VendorNumber, Brand
),

price_reference AS (
    SELECT
        VendorNumber,
        Brand,
        CASE
            WHEN COUNT(DISTINCT PurchasePrice) = 1
            THEN MAX(PurchasePrice)
        END AS reference_cost
    FROM purchase_prices
    GROUP BY VendorNumber, Brand
),

combined AS (
    SELECT
        s.*,
        p.purchase_qty,
        p.purchase_spend,
        r.reference_cost,

        CASE WHEN p.purchase_qty > 0
            THEN p.purchase_spend / p.purchase_qty
        END AS weighted_unit_cost

    FROM sales_summary s

    LEFT JOIN purchase_summary p
        ON s.VendorNumber = p.VendorNumber
        AND s.Brand = p.Brand

    LEFT JOIN price_reference r
        ON s.VendorNumber = r.VendorNumber
        AND s.Brand = r.Brand
)

SELECT *,
    ROUND(sales_qty * weighted_unit_cost, 2)
        AS estimated_cogs,

    ROUND(revenue - sales_qty * weighted_unit_cost, 2)
        AS estimated_gross_profit,

    ROUND(
        100.0 * (revenue - sales_qty * weighted_unit_cost)
        / NULLIF(revenue, 0), 2
    ) AS estimated_margin_pct

FROM combined
ORDER BY revenue DESC;