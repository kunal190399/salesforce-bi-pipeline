-- models/marts/fct_pipeline_summary.sql
-- Core revenue analytics fact table
-- Aggregates opportunity pipeline by stage for BI dashboard consumption
-- Materialized as TABLE for dashboard query performance

WITH opportunities AS (
    SELECT * FROM {{ ref('stg_opportunities') }}
),

accounts AS (
    SELECT
        account_id,
        industry,
        country,
        account_type
    FROM {{ ref('stg_accounts') }}
),

enriched AS (
    SELECT
        o.*,
        a.industry,
        a.country,
        a.account_type
    FROM opportunities o
    LEFT JOIN accounts a ON o.account_id = a.account_id
),

pipeline_summary AS (
    SELECT
        stage_name,
        stage_category,
        fiscal_year,
        fiscal_quarter,
        industry,
        country,

        COUNT(opportunity_id)               AS opportunity_count,
        SUM(amount)                         AS total_amount,
        AVG(amount)                         AS avg_deal_size,
        MIN(amount)                         AS min_deal_size,
        MAX(amount)                         AS max_deal_size,
        SUM(expected_revenue)               AS total_expected_revenue,
        AVG(probability)                    AS avg_probability,
        AVG(days_to_close)                  AS avg_days_to_close,

        COUNT(CASE WHEN is_won THEN 1 END)  AS won_count,
        COUNT(CASE WHEN is_closed THEN 1 END) AS closed_count,

        CURRENT_TIMESTAMP()                 AS _loaded_at

    FROM enriched
    GROUP BY 1, 2, 3, 4, 5, 6
)

SELECT * FROM pipeline_summary
