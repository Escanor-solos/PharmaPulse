-- Query 2: Activity Volume
-- Computes the volume of activities and unique customers visited per rep per month.

WITH monthly_activity AS (
    -- Group activities by rep and the derived month from the visit date
    SELECT 
        rep_id,
        -- Extract YYYY-MM from YYYY-MM-DD
        substr(visit_date, 1, 7) AS month,
        COUNT(*) AS visit_count,
        COUNT(DISTINCT customer_name) AS unique_customers_visited
    FROM activity
    GROUP BY rep_id, substr(visit_date, 1, 7)
)
SELECT 
    r.rep_id,
    r.name,
    r.sales_team,
    ma.month,
    ma.visit_count,
    ma.unique_customers_visited
FROM reps r
JOIN monthly_activity ma ON r.rep_id = ma.rep_id
ORDER BY r.sales_team, r.name, ma.month;
