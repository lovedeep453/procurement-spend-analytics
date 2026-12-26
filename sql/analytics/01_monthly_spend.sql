WITH monthly AS (
    SELECT
        STRFTIME('%Y-%m', PODate) AS month,
        SUM(Dollars) AS total_spend,
        SUM(Quantity) AS total_quantity,
        COUNT(DISTINCT PONumber) AS total_orders
    FROM purchases
    GROUP BY 1
),

comparison AS (
    SELECT *,
        LAG(total_spend) OVER (
            ORDER BY month
        ) AS previous_spend
    FROM monthly
)

SELECT *,
    ROUND(
        100.0 * (total_spend - previous_spend)
        / NULLIF(previous_spend, 0), 2
    ) AS spend_growth_pct
FROM comparison
ORDER BY month;