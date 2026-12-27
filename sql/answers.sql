-- ============================================================
-- ZIPPTO NIGHT OWL: DUCKDB SQL ANSWER QUERIES
-- ============================================================
-- Run from the repository root.
-- Extract source_dataset.zip into data/raw/ before running.
--
-- Required files:
-- data/raw/orders.csv
-- data/raw/stores.csv
-- data/cleaned_delivered_orders.csv.gz
-- data/experiment_assignment.csv
--
-- The cleaned_delivered_orders table contains normalized IST
-- timestamps, standardized city, linked refunds, net_gmv,
-- is_night, launch, on_time, cost fields and contribution.
-- ============================================================


-- ============================================================
-- SETUP: LOAD DATA INTO DUCKDB
-- ============================================================

INSTALL duckdb;
LOAD duckdb;

CREATE OR REPLACE TABLE raw_orders AS
SELECT *
FROM read_csv_auto('data/raw/orders.csv');

CREATE OR REPLACE TABLE stores AS
SELECT *
FROM read_csv_auto('data/raw/stores.csv');

CREATE OR REPLACE TABLE cleaned_delivered_orders AS
SELECT *
FROM read_csv_auto('data/cleaned_delivered_orders.csv.gz');

CREATE OR REPLACE TABLE experiment_assignment AS
SELECT *
FROM read_csv_auto('data/experiment_assignment.csv');


-- ============================================================
-- M1: DATA QUALITY VALIDATION
-- ============================================================

-- 1. Total raw order rows.
SELECT
    COUNT(*) AS raw_order_rows
FROM raw_orders;


-- 2. Duplicate order rows removed.
-- Counts extra rows beyond one row per order_id.
SELECT
    COUNT(*) - COUNT(DISTINCT order_id)
        AS duplicate_order_rows_removed
FROM raw_orders;


-- 3. Raw rows with UTC timestamps.
-- legacy_pos rows are treated as UTC according to the
-- project's timestamp-source cleaning rule.
SELECT
    COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE source_system = 'legacy_pos';


-- 4. Test orders in the raw dataset.
SELECT
    COUNT(*) AS raw_test_orders
FROM raw_orders
WHERE is_test = TRUE;


-- 5. Raw city values before standardization.
SELECT
    city,
    COUNT(*) AS order_rows
FROM raw_orders
GROUP BY city
ORDER BY city;


-- 6. Final cleaned delivered order count.
SELECT
    COUNT(*) AS cleaned_delivered_orders
FROM cleaned_delivered_orders;


-- ============================================================
-- M3: ANSWERS TO THE 12 BUSINESS QUESTIONS
-- ============================================================

-- Q1. Delivered orders after cleaning, all 16 weeks.

SELECT
    COUNT(*) AS delivered_orders_all_weeks
FROM cleaned_delivered_orders;


-- Q2. Net GMV by city since launch, ranked.

SELECT
    city,
    SUM(net_gmv) AS net_gmv_inr
FROM cleaned_delivered_orders
WHERE launch = TRUE
GROUP BY city
ORDER BY net_gmv_inr DESC;


-- Q3. Share of orders since launch that are night orders.

SELECT
    100.0 * COUNT(*) FILTER (WHERE is_night = TRUE)
        / NULLIF(COUNT(*), 0) AS night_order_share_pct
FROM cleaned_delivered_orders
WHERE launch = TRUE;


-- Q4. Average gross order value, night vs day, since launch.

SELECT
    CASE
        WHEN is_night = TRUE THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS orders,
    AVG(gmv) AS average_order_value_inr
FROM cleaned_delivered_orders
WHERE launch = TRUE
GROUP BY is_night
ORDER BY is_night DESC;


-- Q5. On-time delivery percentage, night vs day.

SELECT
    CASE
        WHEN is_night = TRUE THEN 'Night'
        ELSE 'Day'
    END AS period,
    100.0 * AVG(
        CASE WHEN on_time = TRUE THEN 1.0 ELSE 0.0 END
    ) AS on_time_pct
FROM cleaned_delivered_orders
WHERE launch = TRUE
GROUP BY is_night
ORDER BY is_night DESC;


-- Q6. Contribution margin per order, night vs day.
-- Uses the contribution and night-store-cost allocation
-- already calculated in the cleaned dataset.

SELECT
    CASE
        WHEN is_night = TRUE THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS orders,
    SUM(net_revenue) AS net_revenue_inr,
    SUM(rider_cost) AS rider_cost_inr,
    SUM(packaging_cost) AS packaging_cost_inr,
    SUM(night_store_cost_alloc) AS night_store_cost_inr,
    SUM(contribution) AS total_contribution_inr,
    AVG(contribution) AS contribution_per_order_inr
FROM cleaned_delivered_orders
WHERE launch = TRUE
GROUP BY is_night
ORDER BY is_night DESC;


-- Q7. City with the most negative contribution per night order.

SELECT
    city,
    COUNT(*) AS night_orders,
    AVG(contribution) AS contribution_per_night_order_inr
FROM cleaned_delivered_orders
WHERE launch = TRUE
  AND is_night = TRUE
GROUP BY city
ORDER BY contribution_per_night_order_inr ASC
LIMIT 1;


-- Q8. Night repeat rate.
-- Repeat customer = customer with at least two night orders.

WITH per_customer AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM cleaned_delivered_orders
    WHERE launch = TRUE
      AND is_night = TRUE
    GROUP BY customer_id
)

SELECT
    100.0 * COUNT(*) FILTER (WHERE night_orders >= 2)
        / NULLIF(COUNT(*), 0) AS night_repeat_rate_pct,
    COUNT(*) FILTER (WHERE night_orders >= 2)
        AS repeat_customers,
    COUNT(*) AS night_customers
FROM per_customer;


-- Q9. Refund rate: refund GMV is linked to the original
-- delivered order and classified by that order's period.

SELECT
    CASE
        WHEN is_night = TRUE THEN 'Night'
        ELSE 'Day'
    END AS period,
    SUM(refund_abs) AS refunded_gmv_inr,
    SUM(gmv) AS gross_gmv_inr,
    100.0 * SUM(refund_abs)
        / NULLIF(SUM(gmv), 0) AS refund_rate_pct
FROM cleaned_delivered_orders
WHERE launch = TRUE
GROUP BY is_night
ORDER BY is_night DESC;


-- Q10. Duplicate order rows removed.
-- Counts extra rows beyond one row per order_id.

SELECT
    COUNT(*) - COUNT(DISTINCT order_id)
        AS duplicate_order_rows_removed
FROM raw_orders;


-- Q11. Raw rows with UTC timestamps.
-- Based on the project's rule that legacy_pos timestamps
-- are UTC timestamps.

SELECT
    COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE source_system = 'legacy_pos';


-- Q12. Night orders per assigned user and treatment lift.
-- The denominator includes assigned users with zero orders.

WITH assigned AS (
    SELECT
        experiment_group,
        COUNT(DISTINCT customer_id) AS assigned_users
    FROM experiment_assignment
    GROUP BY experiment_group
),

night_orders AS (
    SELECT
        e.experiment_group,
        COUNT(*) AS night_orders
    FROM cleaned_delivered_orders d
    JOIN experiment_assignment e
        USING (customer_id)
    WHERE d.launch = TRUE
      AND d.is_night = TRUE
    GROUP BY e.experiment_group
),

rates AS (
    SELECT
        a.experiment_group,
        a.assigned_users,
        COALESCE(n.night_orders, 0) AS night_orders,
        COALESCE(n.night_orders, 0) * 1.0
            / NULLIF(a.assigned_users, 0)
            AS night_orders_per_assigned_user
    FROM assigned a
    LEFT JOIN night_orders n
        USING (experiment_group)
)

SELECT
    r.*,
    100.0 * (
        (
            SELECT night_orders_per_assigned_user
            FROM rates
            WHERE experiment_group = 'free_delivery'
        )
        /
        NULLIF(
            (
                SELECT night_orders_per_assigned_user
                FROM rates
                WHERE experiment_group = 'control'
            ),
            0
        ) - 1
    ) AS free_delivery_lift_pct
FROM rates r
ORDER BY experiment_group;


-- ============================================================
-- M2: UNIT ECONOMICS BY CITY AND HOUR BAND
-- ============================================================

SELECT
    city,

    CASE
        WHEN hour BETWEEN 0 AND 3
            THEN '00-03 Night'
        WHEN hour BETWEEN 4 AND 5
            THEN '04-05 Early morning'
        WHEN hour BETWEEN 6 AND 21
            THEN '06-21 Day'
        ELSE '22-23 Late night'
    END AS hour_band,

    COUNT(*) AS orders,
    SUM(gmv) AS gmv_inr,
    SUM(net_revenue) AS net_revenue_inr,
    SUM(rider_cost) AS rider_cost_inr,
    SUM(packaging_cost) AS packaging_cost_inr,
    SUM(night_store_cost_alloc) AS night_store_cost_inr,
    SUM(contribution) AS contribution_inr,
    AVG(contribution) AS contribution_per_order_inr

FROM cleaned_delivered_orders
WHERE launch = TRUE

GROUP BY city, hour_band
ORDER BY city, hour_band;


-- ============================================================
-- M2: NIGHT STORE FIXED-COST VALIDATION
-- ============================================================
-- Night store cost = INR 2,300 per night-enabled store
-- per calendar night.
--
-- This query checks the expected pooled fixed-cost total.
-- The end date is derived from the latest IST date in the
-- cleaned delivered-order data. Compare it with the date range
-- used by the Python notebook before treating it as a match.

WITH date_range AS (
    SELECT
        DATE '2026-09-28' AS launch_date,
        MAX(CAST(created_at_ist AS DATE)) AS data_end_date
    FROM cleaned_delivered_orders
),

night_count AS (
    SELECT
        DATE_DIFF(
            'day',
            launch_date,
            data_end_date
        ) + 1 AS calendar_nights
    FROM date_range
),

city_store_count AS (
    SELECT
        city,
        COUNT(*) AS night_enabled_stores
    FROM stores
    WHERE night_enabled = TRUE
    GROUP BY city
)

SELECT
    c.city,
    c.night_enabled_stores,
    n.calendar_nights,
    2300 AS cost_per_store_per_night_inr,
    c.night_enabled_stores
        * n.calendar_nights
        * 2300 AS expected_total_night_store_cost_inr
FROM city_store_count c
CROSS JOIN night_count n
ORDER BY c.city;


-- Compare the fixed night-store cost allocated in the
-- cleaned dataset with the total contribution calculation.

SELECT
    SUM(night_store_cost_alloc)
        AS allocated_night_store_cost_inr,
    SUM(contribution)
        AS total_contribution_inr,
    COUNT(*) FILTER (WHERE is_night = TRUE)
        AS delivered_night_orders
FROM cleaned_delivered_orders
WHERE launch = TRUE;


-- ============================================================
-- M4: EXPERIMENT AOV COMPARISON
-- ============================================================
-- Includes all assigned users.
-- Overall AOV per order is weighted by delivered orders.
-- Average AOV per buyer is conditional on having at least
-- one delivered order; it is not an intention-to-treat metric.

WITH user_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS total_orders,
        SUM(gmv) AS total_gmv
    FROM cleaned_delivered_orders
    WHERE launch = TRUE
    GROUP BY customer_id
),

assigned_users AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        COALESCE(u.total_orders, 0) AS total_orders,
        COALESCE(u.total_gmv, 0) AS total_gmv
    FROM experiment_assignment e
    LEFT JOIN user_orders u
        ON e.customer_id = u.customer_id
)

SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    SUM(total_orders) AS delivered_orders,
    SUM(total_gmv) AS total_gmv_inr,

    SUM(total_gmv)
        / NULLIF(SUM(total_orders), 0)
        AS overall_aov_per_order_inr,

    AVG(
        CASE
            WHEN total_orders > 0
            THEN total_gmv * 1.0 / total_orders
        END
    ) AS average_aov_per_buyer_inr

FROM assigned_users
GROUP BY experiment_group
ORDER BY experiment_group;


-- ============================================================
-- M4: EXPERIMENT ANALYSIS NOTE
-- ============================================================
-- The notebook performs the assigned-user-level
-- intention-to-treat analysis, including users with zero orders,
-- Welch tests and 95% confidence intervals.
--
-- Use the notebook for statistical significance and
-- confidence interval results. Do not treat buyer-only AOV
-- as an intention-to-treat experiment result.
-- ============================================================