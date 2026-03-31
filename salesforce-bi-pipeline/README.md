# Salesforce BI Pipeline — End-to-End ELT with Snowflake & DBT

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![Snowflake](https://img.shields.io/badge/Snowflake-Data%20Warehouse-29B5E8?logo=snowflake)](https://snowflake.com)
[![dbt](https://img.shields.io/badge/dbt-Transformations-FF694B?logo=dbt)](https://getdbt.com)
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboards-F2C811?logo=powerbi)](https://powerbi.microsoft.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> A production-style ELT pipeline that extracts Salesforce CRM data, loads it into Snowflake, transforms it with DBT, and surfaces it through Power BI dashboards — with full data quality validation throughout.

---

## Project Overview

This project simulates a real-world SaaS BI engineering workflow, demonstrating:

- **Extraction** of Salesforce core objects (Accounts, Opportunities, Leads, Activities, Contracts)
- **Loading** into a Snowflake data warehouse with schema design and staging layers
- **Transformation** using DBT with modular models, tests, and documentation
- **Dimensional modelling** using a star schema for analytics-ready fact and dimension tables
- **Data quality validation** with automated checks, anomaly detection, and monitoring
- **Dashboard-ready datasets** aligned with consistent metric definitions

---

## Architecture

```
Salesforce CRM
      │
      ▼
[ Python Extractor ]  ── simulate_salesforce_data.py
      │                   (generates realistic CRM dataset)
      ▼
[ Snowflake Raw Layer ]
  RAW_DB.SALESFORCE.*
      │
      ▼
[ DBT Staging Layer ]
  stg_accounts, stg_opportunities, stg_leads, stg_activities
      │
      ▼
[ DBT Marts Layer ]
  dim_accounts, dim_dates, fct_opportunities, fct_pipeline_summary
      │
      ▼
[ Power BI / Sisense Dashboard ]
  Revenue Pipeline, Win Rate, Lead Conversion, Activity Trends
```

---

## Repository Structure

```
salesforce-bi-pipeline/
├── data/
│   └── salesforce_sample.csv          # Simulated Salesforce dataset (500 records)
├── notebooks/
│   └── eda_salesforce.ipynb           # Exploratory data analysis & quality checks
├── sql/
│   ├── create_raw_schema.sql          # Snowflake raw layer DDL
│   └── create_warehouse.sql           # Snowflake warehouse & database setup
├── dbt/
│   ├── dbt_project.yml
│   ├── models/
│   │   ├── staging/
│   │   │   ├── stg_accounts.sql
│   │   │   ├── stg_opportunities.sql
│   │   │   └── stg_leads.sql
│   │   └── marts/
│   │       ├── dim_accounts.sql
│   │       ├── dim_dates.sql
│   │       ├── fct_opportunities.sql
│   │       └── fct_pipeline_summary.sql
│   └── tests/
│       └── generic_tests.yml
├── dashboards/
│   └── dashboard_spec.md              # Power BI dashboard specification
├── docs/
│   └── data_dictionary.md             # Field definitions and lineage
├── simulate_salesforce_data.py        # Data simulation script
├── pipeline.py                        # Main ELT orchestration script
├── validate_data_quality.py           # Data quality checks
├── requirements.txt
└── README.md
```

---

## Quickstart

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/salesforce-bi-pipeline.git
cd salesforce-bi-pipeline
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Generate the simulated Salesforce dataset
```bash
python simulate_salesforce_data.py
```

### 4. Run data quality validation
```bash
python validate_data_quality.py
```

### 5. Run the full ELT pipeline (requires Snowflake credentials)
```bash
cp .env.example .env
# Add your Snowflake credentials to .env
python pipeline.py
```

### 6. Run DBT transformations
```bash
cd dbt
dbt deps
dbt run
dbt test
dbt docs generate && dbt docs serve
```

---

## Key Technical Features

| Feature | Detail |
|---|---|
| Data simulation | 500 realistic Salesforce records across 5 core objects |
| ELT pattern | Extract → Raw load → DBT transform (not ETL) |
| Dimensional model | Star schema: 2 dimensions, 2 fact tables |
| Data quality | Null checks, referential integrity, range validation, duplicate detection |
| DBT tests | not_null, unique, accepted_values, relationships |
| Documentation | Data dictionary, lineage, field-level descriptions |
| Snowflake features | Staging tables, COPY INTO, MERGE for upserts |

---

## Sample Output — Pipeline Summary

```
[2026-03-31 10:00:01] Starting Salesforce BI Pipeline...
[2026-03-31 10:00:01] Simulated dataset loaded: 500 records
[2026-03-31 10:00:02] Data quality checks passed: 8/8
[2026-03-31 10:00:02] Opportunities by Stage:
  Prospecting        87 records   £2,134,500
  Qualification      73 records   £1,876,200
  Proposal           61 records   £1,654,800
  Negotiation        45 records   £1,287,600
  Closed Won         89 records   £2,456,700
  Closed Lost        71 records   £1,923,400
[2026-03-31 10:00:02] Win Rate: 44.7%
[2026-03-31 10:00:02] Average Deal Size: £27,840
[2026-03-31 10:00:02] Pipeline complete. Ready for Snowflake load.
```

---

## Skills Demonstrated

- **Snowflake**: Schema design, DDL, COPY INTO, MERGE, warehouse sizing
- **DBT**: Modular models, staging/marts pattern, tests, documentation
- **Python**: Data simulation, ELT orchestration, pandas, validation
- **SQL**: Complex joins, CTEs, window functions, aggregations
- **Dimensional modelling**: Star schema, SCD Type 1, fact/dimension separation
- **Data quality**: Automated validation, anomaly detection, monitoring patterns
- **Salesforce data**: Core objects, schema, relationships, data limitations

---

## Author

**Kunal Kamble** — Data Engineer / BI Developer  
MSc Advanced Computer Science (Data Analytics, ML & AI) — University of Liverpool  
[LinkedIn](https://linkedin.com/in/kunal-kamble19) · [GitHub](https://github.com/YOUR_USERNAME)

---

## License

MIT License — see [LICENSE](LICENSE) for details.
