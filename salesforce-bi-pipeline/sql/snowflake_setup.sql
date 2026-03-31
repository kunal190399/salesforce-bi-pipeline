
-- ── Snowflake Setup ────────────────────────────────────────────────────────
CREATE DATABASE IF NOT EXISTS SALESFORCE_DW;
CREATE SCHEMA IF NOT EXISTS SALESFORCE_DW.RAW;
CREATE SCHEMA IF NOT EXISTS SALESFORCE_DW.STAGING;
CREATE SCHEMA IF NOT EXISTS SALESFORCE_DW.MARTS;

CREATE WAREHOUSE IF NOT EXISTS BI_WH
  WAREHOUSE_SIZE = 'XSMALL'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE;

-- ── Raw Layer Tables ───────────────────────────────────────────────────────
CREATE OR REPLACE TABLE SALESFORCE_DW.RAW.ACCOUNTS (
    account_id          VARCHAR(20) PRIMARY KEY,
    account_name        VARCHAR(255),
    industry            VARCHAR(100),
    account_type        VARCHAR(50),
    annual_revenue      FLOAT,
    number_of_employees INT,
    country             VARCHAR(100),
    created_date        DATE,
    last_modified_date  DATE,
    is_active           BOOLEAN,
    _loaded_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
    _source             VARCHAR(50) DEFAULT 'salesforce'
);

CREATE OR REPLACE TABLE SALESFORCE_DW.RAW.OPPORTUNITIES (
    opportunity_id      VARCHAR(20) PRIMARY KEY,
    account_id          VARCHAR(20),
    opportunity_name    VARCHAR(500),
    stage_name          VARCHAR(100),
    amount              FLOAT,
    probability         FLOAT,
    close_date          DATE,
    lead_source         VARCHAR(100),
    is_won              BOOLEAN,
    is_closed           BOOLEAN,
    created_date        DATE,
    last_modified_date  DATE,
    fiscal_quarter      VARCHAR(10),
    fiscal_year         INT,
    _loaded_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP(),
    _source             VARCHAR(50) DEFAULT 'salesforce'
);

-- ── COPY INTO (ELT Load Pattern) ───────────────────────────────────────────
COPY INTO SALESFORCE_DW.RAW.ACCOUNTS
FROM @SALESFORCE_DW.RAW.SALESFORCE_STAGE/accounts.csv
FILE_FORMAT = (TYPE = CSV FIELD_OPTIONALLY_ENCLOSED_BY = '"' SKIP_HEADER = 1)
ON_ERROR = 'CONTINUE';

COPY INTO SALESFORCE_DW.RAW.OPPORTUNITIES
FROM @SALESFORCE_DW.RAW.SALESFORCE_STAGE/opportunities.csv
FILE_FORMAT = (TYPE = CSV FIELD_OPTIONALLY_ENCLOSED_BY = '"' SKIP_HEADER = 1)
ON_ERROR = 'CONTINUE';
