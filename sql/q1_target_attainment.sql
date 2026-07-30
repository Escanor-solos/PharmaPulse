-- Query 1: Target Attainment
-- Computes the target attainment percentage for each field rep per month.
-- Attainment is defined as actual sales divided by the sales target.

WITH rep_attainment AS (
    -- Join sales and targets to get sales and targets for each rep by month
    SELECT 
        s.rep_id,
        s.month,
        s.actual_sales,
        t.sales_target,
        -- Calculate attainment percentage, handling potential division by zero
        (s.actual_sales / NULLIF(t.sales_target, 0)) * 100 AS attainment_pct
    FROM sales s
    JOIN targets t ON s.rep_id = t.rep_id AND s.month = t.month
)
SELECT 
    r.rep_id,
    r.name,
    r.sales_team,
    ra.month,
    ra.sales_target,
    ra.actual_sales,
    ra.attainment_pct
FROM reps r
JOIN rep_attainment ra ON r.rep_id = ra.rep_id
ORDER BY r.sales_team, r.name, ra.month;
