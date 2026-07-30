-- Query 5: Data Quality Checks
-- Performs multiple checks for data anomalies and outputs a unified issue log.

-- Check 1: NULL customer names in the activity table
SELECT 
    'NULL_CUSTOMER_NAME' AS check_name,
    COUNT(*) AS issue_count,
    'Activity records missing a customer_name' AS details
FROM activity
WHERE customer_name IS NULL

UNION ALL

-- Check 2: Duplicate rows in activity table
-- Defined as same rep_id, visit_date, customer_name, and product_name
SELECT 
    'DUPLICATE_ACTIVITY' AS check_name,
    SUM(duplicate_count) AS issue_count,
    'Duplicate visits logged for the same rep, date, customer, and product' AS details
FROM (
    SELECT COUNT(*) - 1 AS duplicate_count
    FROM activity
    GROUP BY rep_id, visit_date, customer_name, product_name
    HAVING COUNT(*) > 1
)

UNION ALL

-- Check 3: Orphaned rep_ids in the sales table
SELECT 
    'ORPHAN_SALES_REP' AS check_name,
    COUNT(*) AS issue_count,
    'Sales records referencing a rep_id that does not exist in reps table' AS details
FROM sales
WHERE rep_id NOT IN (SELECT rep_id FROM reps)

UNION ALL

-- Check 4: Orphaned rep_ids in the activity table
SELECT 
    'ORPHAN_ACTIVITY_REP' AS check_name,
    COUNT(*) AS issue_count,
    'Activity records referencing a rep_id that does not exist in reps table' AS details
FROM activity
WHERE rep_id NOT IN (SELECT rep_id FROM reps)

UNION ALL

-- Check 5: Months in sales with no matching target
SELECT 
    'MISSING_TARGET' AS check_name,
    COUNT(*) AS issue_count,
    'Sales records for a month that has no defined target for the rep' AS details
FROM sales s
LEFT JOIN targets t ON s.rep_id = t.rep_id AND s.month = t.month
WHERE t.sales_target IS NULL;
