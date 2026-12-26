WITH opening AS (
    SELECT
        InventoryId,
        MAX(Description) AS product_name,
        MAX(Store) AS store,
        SUM(onHand) AS opening_stock,
        COUNT(*) AS opening_rows
    FROM begin_inventory
    WHERE startDate = '2024-01-01'
    GROUP BY InventoryId
),

closing AS (
    SELECT
        InventoryId,
        SUM(onHand) AS closing_stock,
        COUNT(*) AS closing_rows
    FROM end_inventory
    WHERE endDate = '2024-12-31'
    GROUP BY InventoryId
),

sales_summary AS (
    SELECT
        InventoryId,
        SUM(SalesQuantity) AS units_sold,
        SUM(SalesDollars) AS revenue
    FROM sales
    WHERE SalesDate >= '2024-01-01'
      AND SalesDate < '2025-01-01'
    GROUP BY InventoryId
),

combined AS (
    SELECT
        o.InventoryId,
        o.product_name,
        o.store,
        o.opening_stock,
        c.closing_stock,
        s.units_sold,
        s.revenue,
        o.opening_rows,
        c.closing_rows,

        (o.opening_stock + c.closing_stock) / 2.0
            AS avg_inventory

    FROM opening o

    LEFT JOIN closing c
        ON o.InventoryId = c.InventoryId

    LEFT JOIN sales_summary s
        ON o.InventoryId = s.InventoryId
),

metrics AS (
    SELECT *,
        CASE
            WHEN opening_rows = 1
             AND closing_rows = 1
             AND avg_inventory > 0
             AND units_sold >= 0
            THEN ROUND(units_sold / avg_inventory, 2)
        END AS unit_turnover

    FROM combined
)

SELECT *,
    CASE
        WHEN closing_stock IS NULL THEN 'Missing Snapshot'
        WHEN opening_rows > 1 OR closing_rows > 1
            THEN 'Review Snapshot'
        WHEN units_sold IS NULL THEN 'No Recorded Sales'
        WHEN unit_turnover IS NULL THEN 'Review Required'
        WHEN unit_turnover < 2 THEN 'Slow Moving'
        WHEN unit_turnover < 5 THEN 'Moderate'
        ELSE 'Fast Moving'
    END AS inventory_status

FROM metrics
ORDER BY closing_stock DESC;