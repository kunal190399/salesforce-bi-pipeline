-- models/staging/stg_accounts.sql
-- Staging model for Salesforce Accounts
-- Cleans, casts, and standardises raw account data

WITH source AS (
    SELECT * FROM {{ source('salesforce_raw', 'accounts') }}
),

staged AS (
    SELECT
        account_id,
        TRIM(INITCAP(account_name))             AS account_name,
        TRIM(industry)                           AS industry,
        TRIM(account_type)                       AS account_type,
        COALESCE(annual_revenue, 0)::FLOAT       AS annual_revenue,
        COALESCE(number_of_employees, 0)::INT    AS number_of_employees,
        TRIM(country)                            AS country,
        created_date::DATE                       AS created_date,
        last_modified_date::DATE                 AS last_modified_date,
        is_active::BOOLEAN                       AS is_active,
        CURRENT_TIMESTAMP()                      AS _loaded_at,
        'salesforce'                             AS _source

    FROM source
    WHERE account_id IS NOT NULL
)

SELECT * FROM staged
