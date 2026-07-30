-- Query 4: Region Rollup
-- Aggregates performance, sales, and activity metrics at the regional (sales_team) level per month.

WITH rep_months AS (
    -- Get a distinct list of all rep-months across both sales and activity
    SELECT rep_id, month FROM sales
    UNION
    SELECT rep_id, substr(visit_date, 1, 7) AS month FROM activity
),
monthly_metrics AS (
    -- Aggregate metrics for each rep-month
    SELECT 
        rm.rep_id,
        r.sales_team,
        rm.month,
        s.actual_sales,
        s.total_quantity,
        (s.actual_sales / NULLIF(t.sales_target, 0)) * 100 AS attainment_pct,
        COUNT(a.visit_date) AS visit_count
    FROM rep_months rm
    JOIN reps r ON rm.rep_id = r.rep_id
    LEFT JOIN sales s ON rm.rep_id = s.rep_id AND rm.month = s.month
    LEFT JOIN targets t ON rm.rep_id = t.rep_id AND rm.month = t.month
    LEFT JOIN activity a ON rm.rep_id = a.rep_id AND rm.month = substr(a.visit_date, 1, 7)
    GROUP BY rm.rep_id, r.sales_team, rm.month, s.actual_sales, s.total_quantity, t.sales_target
)
-- Roll up metrics to the regional (sales_team) level
SELECT 
    sales_team,
    month,
    COUNT(DISTINCT rep_id) AS num_reps,
    AVG(attainment_pct) AS avg_attainment_pct,
    SUM(actual_sales) AS total_sales,
    SUM(total_quantity) AS total_quantity,
    SUM(visit_count) AS total_visits
FROM monthly_metrics
GROUP BY sales_team, month
ORDER BY sales_team, month;
