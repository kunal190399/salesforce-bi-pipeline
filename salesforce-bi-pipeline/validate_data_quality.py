"""
validate_data_quality.py
─────────────────────────
Automated data quality checks across all Salesforce datasets.
Validates nulls, duplicates, referential integrity, value ranges,
and business rule consistency — mirroring production DQ frameworks.

Author: Kunal Kamble
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

PASS = "✓ PASS"
FAIL = "✗ FAIL"
WARN = "⚠ WARN"

results = []


def check(name, condition, level="error", detail=""):
    status = PASS if condition else (FAIL if level == "error" else WARN)
    results.append({"check": name, "status": status, "detail": detail})
    icon = "✓" if condition else ("✗" if level == "error" else "⚠")
    print(f"  {icon} {name}" + (f"  [{detail}]" if detail else ""))
    return condition


def section(title):
    print(f"\n── {title} {'─' * (45 - len(title))}")


def load_data():
    path = "data"
    if not os.path.exists(path):
        print("ERROR: Run simulate_salesforce_data.py first.")
        exit(1)
    return {
        "accounts":      pd.read_csv(f"{path}/accounts.csv"),
        "opportunities": pd.read_csv(f"{path}/opportunities.csv"),
        "leads":         pd.read_csv(f"{path}/leads.csv"),
        "activities":    pd.read_csv(f"{path}/activities.csv"),
        "contacts":      pd.read_csv(f"{path}/contacts.csv"),
    }


def run_checks(data):
    acc = data["accounts"]
    opp = data["opportunities"]
    leads = data["leads"]
    act = data["activities"]
    con = data["contacts"]

    # ── Completeness ──────────────────────────────────────────────────────────
    section("Completeness Checks")

    check("Accounts: no null account_id",
          acc["account_id"].notna().all())
    check("Accounts: no null account_name",
          acc["account_name"].notna().all())
    check("Opportunities: no null opportunity_id",
          opp["opportunity_id"].notna().all())
    check("Opportunities: no null amount",
          opp["amount"].notna().all())
    check("Opportunities: no null stage_name",
          opp["stage_name"].notna().all())
    check("Leads: no null lead_id",
          leads["lead_id"].notna().all())
    check("Leads: no null status",
          leads["status"].notna().all())
    check("Activities: no null activity_id",
          act["activity_id"].notna().all())

    # ── Uniqueness ────────────────────────────────────────────────────────────
    section("Uniqueness Checks")

    dup_acc = acc["account_id"].duplicated().sum()
    check("Accounts: unique account_id",
          dup_acc == 0, detail=f"{dup_acc} duplicates found" if dup_acc else "")

    dup_opp = opp["opportunity_id"].duplicated().sum()
    check("Opportunities: unique opportunity_id",
          dup_opp == 0, detail=f"{dup_opp} duplicates found" if dup_opp else "")

    dup_lead = leads["lead_id"].duplicated().sum()
    check("Leads: unique lead_id",
          dup_lead == 0, detail=f"{dup_lead} duplicates found" if dup_lead else "")

    dup_act = act["activity_id"].duplicated().sum()
    check("Activities: unique activity_id",
          dup_act == 0, detail=f"{dup_act} duplicates found" if dup_act else "")

    # ── Referential Integrity ─────────────────────────────────────────────────
    section("Referential Integrity Checks")

    valid_acc_ids = set(acc["account_id"])
    opp_orphans = (~opp["account_id"].isin(valid_acc_ids)).sum()
    check("Opportunities: all account_ids exist in Accounts",
          opp_orphans == 0,
          detail=f"{opp_orphans} orphaned records" if opp_orphans else "")

    con_orphans = (~con["account_id"].isin(valid_acc_ids)).sum()
    check("Contacts: all account_ids exist in Accounts",
          con_orphans == 0,
          detail=f"{con_orphans} orphaned records" if con_orphans else "")

    valid_opp_ids = set(opp["opportunity_id"])
    act_orphans = (~act["opportunity_id"].isin(valid_opp_ids)).sum()
    check("Activities: all opportunity_ids exist in Opportunities",
          act_orphans == 0,
          detail=f"{act_orphans} orphaned records" if act_orphans else "")

    # ── Value Range & Business Rules ──────────────────────────────────────────
    section("Business Rule Checks")

    neg_amounts = (opp["amount"] <= 0).sum()
    check("Opportunities: all amounts > 0",
          neg_amounts == 0,
          detail=f"{neg_amounts} zero/negative amounts" if neg_amounts else "")

    invalid_prob = ((opp["probability"] < 0) | (opp["probability"] > 100)).sum()
    check("Opportunities: probability between 0 and 100",
          invalid_prob == 0,
          detail=f"{invalid_prob} invalid values" if invalid_prob else "")

    valid_stages = {"Prospecting", "Qualification", "Needs Analysis",
                    "Proposal/Price Quote", "Negotiation/Review",
                    "Closed Won", "Closed Lost"}
    invalid_stages = (~opp["stage_name"].isin(valid_stages)).sum()
    check("Opportunities: valid stage values",
          invalid_stages == 0,
          detail=f"{invalid_stages} invalid stages" if invalid_stages else "")

    won_not_closed = opp[(opp["is_won"] == True) & (opp["is_closed"] == False)].shape[0]
    check("Opportunities: won records are always closed",
          won_not_closed == 0,
          detail=f"{won_not_closed} inconsistent records" if won_not_closed else "")

    converted_leads = leads[leads["is_converted"] == True]
    unconverted_status = converted_leads[converted_leads["status"] != "Converted"].shape[0]
    check("Leads: converted leads have status='Converted'",
          unconverted_status == 0,
          detail=f"{unconverted_status} inconsistent records" if unconverted_status else "")

    neg_revenue = (acc["annual_revenue"] < 0).sum()
    check("Accounts: no negative annual_revenue",
          neg_revenue == 0,
          detail=f"{neg_revenue} negative values" if neg_revenue else "")

    # ── Volume Anomaly Detection ───────────────────────────────────────────────
    section("Volume & Anomaly Checks")

    check("Accounts: record count within expected range (50–500)",
          50 <= len(acc) <= 500,
          level="warning", detail=f"{len(acc)} records")

    check("Opportunities: record count within expected range (50–1000)",
          50 <= len(opp) <= 1000,
          level="warning", detail=f"{len(opp)} records")

    high_value = (opp["amount"] > 500_000).sum()
    check("Opportunities: high-value deals (>£500k) < 5% of total",
          high_value / len(opp) < 0.05,
          level="warning",
          detail=f"{high_value} records ({high_value/len(opp)*100:.1f}%)")

    win_rate = opp[opp["is_won"]].shape[0] / opp[opp["is_closed"]].shape[0] * 100
    check("Win rate within expected range (20%–70%)",
          20 <= win_rate <= 70,
          level="warning",
          detail=f"Win rate: {win_rate:.1f}%")


def summary():
    passed = sum(1 for r in results if r["status"] == PASS)
    failed = sum(1 for r in results if r["status"] == FAIL)
    warned = sum(1 for r in results if r["status"] == WARN)
    total = len(results)

    print("\n" + "=" * 49)
    print(f"  DATA QUALITY REPORT  —  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 49)
    print(f"  Total checks:  {total}")
    print(f"  Passed:        {passed}  ✓")
    print(f"  Warnings:      {warned}  ⚠")
    print(f"  Failed:        {failed}  ✗")
    print(f"  Score:         {passed/total*100:.0f}%")
    print("=" * 49)

    if failed > 0:
        print("\n  Failed checks:")
        for r in results:
            if r["status"] == FAIL:
                print(f"    ✗ {r['check']}")
    if failed == 0:
        print("\n  All critical checks passed. Dataset is pipeline-ready.")


if __name__ == "__main__":
    print("=" * 49)
    print("  Salesforce Data Quality Validator")
    print("=" * 49)
    data = load_data()
    run_checks(data)
    summary()
