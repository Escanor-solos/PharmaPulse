-- schema.sql
-- Defines the foundational tables for the Field Rep Performance & Territory Analysis reporting cycle.

-- 1. REPS Table
-- Represents the organizational structure of the sales force.
-- 'sales_team' acts as the geographical region.
-- This table is critical for aggregating performance at the manager and region level.
CREATE TABLE IF NOT EXISTS reps (
    rep_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    manager TEXT,
    sales_team TEXT  -- acts as 'region'
);

-- 2. TARGETS Table
-- Stores the monthly sales quotas for each sales representative.
-- The 'month' column uses 'YYYY-MM' format for easy time-series alignment.
-- Compares against actual sales to determine quota attainment.
CREATE TABLE IF NOT EXISTS targets (
    rep_id INTEGER,
    month TEXT,  -- 'YYYY-MM' format
    sales_target REAL,
    FOREIGN KEY (rep_id) REFERENCES reps(rep_id)
);

-- 3. ACTIVITY Table
-- Logs individual interactions and product detailing by sales reps.
-- Represents the granular activities that drive sales.
-- Includes derived 'visit_date' for daily level analysis and 'customer_name' as a proxy for the HCP/institution.
CREATE TABLE IF NOT EXISTS activity (
    rep_id INTEGER,
    visit_date TEXT,  -- 'YYYY-MM-DD' derived
    customer_name TEXT,  -- proxy for doctor_id
    channel TEXT,
    sub_channel TEXT,
    product_name TEXT,
    product_class TEXT,
    FOREIGN KEY (rep_id) REFERENCES reps(rep_id)
);

-- 4. SALES Table
-- Aggregated monthly actual sales performance per representative.
-- Pre-aggregated to 'YYYY-MM' to match the targets table.
-- Tracks total revenue (actual_sales), volume (total_quantity), and transaction frequency.
CREATE TABLE IF NOT EXISTS sales (
    rep_id INTEGER,
    month TEXT,  -- 'YYYY-MM' format
    actual_sales REAL,
    total_quantity INTEGER,
    num_transactions INTEGER,
    FOREIGN KEY (rep_id) REFERENCES reps(rep_id)
);
