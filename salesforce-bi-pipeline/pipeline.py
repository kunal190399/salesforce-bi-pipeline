"""
pipeline.py
────────────
Main ELT orchestration script.
Simulates the full Salesforce → Snowflake data pipeline:
  1. Extract — load from CSVs (representing Salesforce API extracts)
  2. Validate — run data quality checks
  3. Transform — apply staging transformations
  4. Load — print Snowflake-ready COPY INTO statements
  5. Summarise — produce pipeline execution report

In production this connects to Snowflake via snowflake-connector-python.
Credentials are loaded from environment variables (.env).

Author: Kunal Kamble
"""

import pandas as pd
import numpy as np
import os
import json
from datetime import datetime

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


# ── Logging ───────────────────────────────────────────────────────────────────

def log(msg, level="INFO"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    icons = {"INFO": "►", "SUCCESS": "✓", "WARN": "⚠", "ERROR": "✗", "STEP": "━"}
    print(f"[{timestamp}] {icons.get(level, '•')} {msg}")


# ── Extract ───────────────────────────────────────────────────────────────────

def extract(table_name):
    path = f"data/{table_name}.csv"
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found: {path}. Run simulate_salesforce_data.py first.")
    df = pd.read_csv(path)
    log(f"Extracted {table_name}: {len(df):,} records, {len(df.columns)} columns", "SUCCESS")
    return df


# ── Transform — Staging Layer ─────────────────────────────────────────────────

def transform_accounts(df):
    """
    Staging transformation for Accounts.
    - Standardise column names to snake_case
    - Cast data types
    - Add metadata columns
    - Filter inactive records for clean mart
    """
    df = df.copy()
    df["account_name"] = df["account_name"].str.strip().str.title()
    df["industry"] = df["industry"].str.strip()
    df["country"] = df["country"].str.strip()
    df["annual_revenue"] = pd.to_numeric(df["annual_revenue"], errors="coerce").fillna(0)
    df["number_of_employees"] = pd.to_numeric(df["number_of_employees"], errors="coerce").fillna(0).astype(int)
    df["created_date"] = pd.to_datetime(df["created_date"])
    df["last_modified_date"] = pd.to_datetime(df["last_modified_date"])
    df["_loaded_at"] = datetime.now()
    df["_source"] = "salesforce"
    log(f"  Accounts staging: {len(df)} records transformed", "SUCCESS")
    return df


def transform_opportunities(df, accounts_df):
    """
    Staging transformation for Opportunities.
    - Derive fiscal period fields
    - Calculate days to close
    - Add win/loss flag
    - Enforce referential integrity
    """
    df = df.copy()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
    df["probability"] = pd.to_numeric(df["probability"], errors="coerce").clip(0, 100)
    df["close_date"] = pd.to_datetime(df["close_date"])
    df["created_date"] = pd.to_datetime(df["created_date"])
    df["days_to_close"] = (df["close_date"] - df["created_date"]).dt.days
    df["expected_revenue"] = (df["amount"] * df["probability"] / 100).round(2)
    df["stage_category"] = df["stage_name"].apply(
        lambda x: "Won" if x == "Closed Won" else ("Lost" if x == "Closed Lost" else "Open")
    )
    valid_account_ids = set(accounts_df["account_id"])
    invalid = ~df["account_id"].isin(valid_account_ids)
    if invalid.sum() > 0:
        log(f"  WARNING: {invalid.sum()} opportunities with invalid account_id — excluded", "WARN")
        df = df[~invalid]
    df["_loaded_at"] = datetime.now()
    df["_source"] = "salesforce"
    log(f"  Opportunities staging: {len(df)} records transformed", "SUCCESS")
    return df


def transform_leads(df):
    df = df.copy()
    df["first_name"] = df["first_name"].str.strip().str.title()
    df["last_name"] = df["last_name"].str.strip().str.title()
    df["full_name"] = df["first_name"] + " " + df["last_name"]
    df["company"] = df["company"].str.strip()
    df["created_date"] = pd.to_datetime(df["created_date"])
    df["_loaded_at"] = datetime.now()
    df["_source"] = "salesforce"
    log(f"  Leads staging: {len(df)} records transformed", "SUCCESS")
    return df


def transform_activities(df):
    df = df.copy()
    df["activity_date"] = pd.to_datetime(df["activity_date"])
    df["day_of_week"] = df["activity_date"].dt.day_name()
    df["month"] = df["activity_date"].dt.month
    df["quarter"] = df["activity_date"].dt.quarter
    df["year"] = df["activity_date"].dt.year
    df["_loaded_at"] = datetime.now()
    df["_source"] = "salesforce"
    log(f"  Activities staging: {len(df)} records transformed", "SUCCESS")
    return df


# ── Mart Layer ────────────────────────────────────────────────────────────────

def build_pipeline_summary(opps_df):
    """
    Produces fct_pipeline_summary — the core revenue analytics fact table.
    Aggregates opportunity data by stage for dashboard consumption.
    """
    summary = opps_df.groupby("stage_name").agg(
        record_count=("opportunity_id", "count"),
        total_amount=("amount", "sum"),
        avg_amount=("amount", "mean"),
        avg_probability=("probability", "mean"),
        total_expected_revenue=("expected_revenue", "sum"),
    ).reset_index()
    summary["total_amount"] = summary["total_amount"].round(2)
    summary["avg_amount"] = summary["avg_amount"].round(2)
    summary["avg_probability"] = summary["avg_probability"].round(1)
    summary["total_expected_revenue"] = summary["total_expected_revenue"].round(2)
    return summary


def build_lead_conversion(leads_df):
    total = len(leads_df)
    converted = leads_df["is_converted"].sum()
    by_source = leads_df.groupby("lead_source").agg(
        total_leads=("lead_id", "count"),
        converted=("is_converted", "sum"),
    ).reset_index()
    by_source["conversion_rate_pct"] = (by_source["converted"] / by_source["total_leads"] * 100).round(1)
    return by_source.sort_values("conversion_rate_pct", ascending=False)


# ── Snowflake Load Statements ─────────────────────────────────────────────────

def generate_snowflake_ddl():
    return """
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
"""


# ── Main Pipeline ─────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  Salesforce → Snowflake BI Pipeline")
    print(f"  Run date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    # EXTRACT
    log("STEP 1: Extract", "STEP")
    accounts_raw = extract("accounts")
    opportunities_raw = extract("opportunities")
    leads_raw = extract("leads")
    activities_raw = extract("activities")

    # TRANSFORM — STAGING
    log("STEP 2: Transform (Staging Layer)", "STEP")
    accounts_stg = transform_accounts(accounts_raw)
    opportunities_stg = transform_opportunities(opportunities_raw, accounts_stg)
    leads_stg = transform_leads(leads_raw)
    activities_stg = transform_activities(activities_raw)

    # TRANSFORM — MARTS
    log("STEP 3: Build Mart Layer", "STEP")
    pipeline_summary = build_pipeline_summary(opportunities_stg)
    lead_conversion = build_lead_conversion(leads_stg)
    log("  fct_pipeline_summary built", "SUCCESS")
    log("  fct_lead_conversion built", "SUCCESS")

    # LOAD — Save transformed outputs
    log("STEP 4: Save Transformed Outputs", "STEP")
    os.makedirs("data/transformed", exist_ok=True)
    accounts_stg.to_csv("data/transformed/stg_accounts.csv", index=False)
    opportunities_stg.to_csv("data/transformed/stg_opportunities.csv", index=False)
    leads_stg.to_csv("data/transformed/stg_leads.csv", index=False)
    activities_stg.to_csv("data/transformed/stg_activities.csv", index=False)
    pipeline_summary.to_csv("data/transformed/fct_pipeline_summary.csv", index=False)
    lead_conversion.to_csv("data/transformed/fct_lead_conversion.csv", index=False)
    log("  All staged datasets written to data/transformed/", "SUCCESS")

    # GENERATE SNOWFLAKE DDL
    ddl = generate_snowflake_ddl()
    with open("sql/snowflake_setup.sql", "w") as f:
        f.write(ddl)
    log("  Snowflake DDL written to sql/snowflake_setup.sql", "SUCCESS")

    # PIPELINE SUMMARY REPORT
    log("STEP 5: Pipeline Summary Report", "STEP")
    closed = opportunities_stg[opportunities_stg["is_closed"]]
    won = opportunities_stg[opportunities_stg["is_won"]]
    open_pipeline = opportunities_stg[~opportunities_stg["is_closed"]]

    print("\n" + "─" * 55)
    print("  PIPELINE SUMMARY")
    print("─" * 55)
    print(f"  Open pipeline value:   £{open_pipeline['amount'].sum():>14,.0f}")
    print(f"  Closed Won revenue:    £{won['amount'].sum():>14,.0f}")
    print(f"  Win rate:              {len(won)/len(closed)*100:>13.1f}%")
    print(f"  Avg deal size:         £{opportunities_stg['amount'].mean():>14,.0f}")
    print(f"  Lead conversion rate:  {leads_stg['is_converted'].mean()*100:>13.1f}%")
    print("─" * 55)
    print("\n  Pipeline by Stage:")
    for _, row in pipeline_summary.iterrows():
        print(f"  {row['stage_name']:<28} {int(row['record_count']):>4} deals   £{row['total_amount']:>12,.0f}")
    print("─" * 55)
    print("\n  Lead Conversion by Source:")
    for _, row in lead_conversion.iterrows():
        print(f"  {row['lead_source']:<22} {int(row['total_leads']):>4} leads   {row['conversion_rate_pct']:>5.1f}% converted")
    print("─" * 55)
    print(f"\n✓ Pipeline complete at {datetime.now().strftime('%H:%M:%S')}")
    print("  Next: run DBT transformations (cd dbt && dbt run)")


if __name__ == "__main__":
    main()
