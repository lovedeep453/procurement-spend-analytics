WITH vendor_spend AS (
    SELECT
        VendorNumber,
        MAX(VendorName) AS vendor_name,
        COUNT(DISTINCT VendorName) AS name_variants,
        SUM(Dollars) AS total_spend,
        SUM(Quantity) AS total_quantity,
        COUNT(DISTINCT PONumber) AS total_orders
    FROM purchases
    GROUP BY VendorNumber
)

SELECT *,
    DENSE_RANK() OVER (
        ORDER BY total_spend DESC
    ) AS spend_rank,

    ROUND(
        100.0 * total_spend /
        NULLIF(SUM(total_spend) OVER (), 0), 2
    ) AS spend_share_pct

FROM vendor_spend
ORDER BY spend_rank;