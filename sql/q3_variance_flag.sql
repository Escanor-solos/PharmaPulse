-- Query 3: Variance Flag
-- Identifies sales reps whose performance significantly deviates from their team's average.

WITH rep_attainment AS (
    -- CTE 1: Compute attainment per rep per month (from Q1 logic)
    SELECT 
        s.rep_id,
        s.month,
        (s.actual_sales / NULLIF(t.sales_target, 0)) * 100 AS attainment_pct
    FROM sales s
    JOIN targets t ON s.rep_id = t.rep_id AND s.month = t.month
),
team_attainment AS (
    -- Join with reps to associate team information with attainment
    SELECT 
        r.rep_id,
        r.name,
        r.sales_team,
        ra.month,
        ra.attainment_pct
    FROM rep_attainment ra
    JOIN reps r ON ra.rep_id = r.rep_id
),
team_stats AS (
    -- CTE 2: Compute team-level average and standard deviation per month
    -- We calculate population stddev mathematically for broad SQLite compatibility:
    -- STDDEV = SQRT(AVG(x^2) - AVG(x)^2)
    SELECT 
        sales_team,
        month,
        AVG(attainment_pct) AS team_avg_attainment,
        SQRT(
            AVG(attainment_pct * attainment_pct) - 
            (AVG(attainment_pct) * AVG(attainment_pct))
        ) AS team_stddev
    FROM team_attainment
    GROUP BY sales_team, month
),
z_scores AS (
    -- CTE 3: Compute z-score for each rep
    -- z_score = (rep_attainment - team_avg) / team_stddev
    SELECT 
        ta.rep_id,
        ta.name,
        ta.sales_team,
        ta.month,
        ta.attainment_pct,
        ts.team_avg_attainment,
        (ta.attainment_pct - ts.team_avg_attainment) / NULLIF(ts.team_stddev, 0) AS z_score
    FROM team_attainment ta
    JOIN team_stats ts ON ta.sales_team = ts.sales_team AND ta.month = ts.month
)
-- Final: Flag reps where ABS(z_score) > 1.5 as OVER or UNDER performer
SELECT 
    rep_id,
    name,
    sales_team,
    month,
    attainment_pct,
    team_avg_attainment,
    z_score,
    CASE 
        WHEN z_score > 1.5 THEN 'OVER'
        WHEN z_score < -1.5 THEN 'UNDER'
    END AS flag
FROM z_scores
WHERE ABS(z_score) > 1.5;
