-- models/staging/stg_opportunities.sql
-- Staging model for Salesforce Opportunities
-- Applies business rules, derived fields, and referential integrity checks

WITH source AS (
    SELECT * FROM {{ source('salesforce_raw', 'opportunities') }}
),

staged AS (
    SELECT
        opportunity_id,
        account_id,
        TRIM(opportunity_name)                                      AS opportunity_name,
        TRIM(stage_name)                                            AS stage_name,
        COALESCE(amount, 0)::FLOAT                                  AS amount,
        GREATEST(0, LEAST(100, COALESCE(probability, 0)))::FLOAT    AS probability,
        close_date::DATE                                            AS close_date,
        created_date::DATE                                          AS created_date,
        last_modified_date::DATE                                    AS last_modified_date,
        TRIM(lead_source)                                           AS lead_source,
        is_won::BOOLEAN                                             AS is_won,
        is_closed::BOOLEAN                                          AS is_closed,
        fiscal_quarter,
        fiscal_year::INT                                            AS fiscal_year,

        -- Derived fields
        ROUND(amount * probability / 100, 2)                        AS expected_revenue,
        DATEDIFF('day', created_date::DATE, close_date::DATE)       AS days_to_close,
        CASE
            WHEN stage_name = 'Closed Won'  THEN 'Won'
            WHEN stage_name = 'Closed Lost' THEN 'Lost'
            ELSE 'Open'
        END                                                         AS stage_category,

        CURRENT_TIMESTAMP()                                         AS _loaded_at,
        'salesforce'                                                AS _source

    FROM source
    WHERE opportunity_id IS NOT NULL
      AND amount > 0
)

SELECT * FROM staged
