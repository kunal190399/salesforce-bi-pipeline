"""
simulate_salesforce_data.py
────────────────────────────
Generates a realistic Salesforce CRM dataset across 5 core objects:
Accounts, Opportunities, Leads, Activities, Contacts.

Designed to mirror real Salesforce schema structure and data patterns
for use in ELT pipeline development and BI dashboard prototyping.

Author: Kunal Kamble
"""

import pandas as pd
import numpy as np
import random
import uuid
from datetime import datetime, timedelta
import os

random.seed(42)
np.random.seed(42)

# ── Constants ─────────────────────────────────────────────────────────────────

INDUSTRIES = ["Technology", "Financial Services", "Healthcare", "Manufacturing",
              "Retail", "Energy", "Media", "Education", "Government", "Consulting"]

ACCOUNT_TYPES = ["Customer", "Prospect", "Partner", "Competitor"]

OPP_STAGES = ["Prospecting", "Qualification", "Needs Analysis",
              "Proposal/Price Quote", "Negotiation/Review", "Closed Won", "Closed Lost"]

STAGE_PROBABILITIES = [0.15, 0.14, 0.13, 0.13, 0.10, 0.18, 0.17]

LEAD_SOURCES = ["Web", "Phone Inquiry", "Partner Referral", "Purchased List",
                "Trade Show", "Social Media", "Email Campaign", "Cold Call"]

LEAD_STATUSES = ["Open", "Working", "Converted", "Unqualified"]

ACTIVITY_TYPES = ["Call", "Email", "Meeting", "Demo", "Follow-up", "Proposal Sent"]

COUNTRIES = ["United Kingdom", "United States", "Germany", "France",
             "Netherlands", "Australia", "Canada", "Sweden"]

N_ACCOUNTS = 100
N_OPPORTUNITIES = 200
N_LEADS = 100
N_ACTIVITIES = 100
N_CONTACTS = 100


def generate_id(prefix=""):
    return prefix + str(uuid.uuid4()).replace("-", "")[:15].upper()


def random_date(start_days_ago=730, end_days_ago=0):
    start = datetime.now() - timedelta(days=start_days_ago)
    end = datetime.now() - timedelta(days=end_days_ago)
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


# ── Accounts ──────────────────────────────────────────────────────────────────

def generate_accounts(n=N_ACCOUNTS):
    accounts = []
    for _ in range(n):
        created = random_date(730, 30)
        accounts.append({
            "account_id": generate_id("ACC"),
            "account_name": f"{random.choice(['Apex', 'Nova', 'Crest', 'Peak', 'Vertex', 'Orbit', 'Nexus', 'Prism'])} "
                            f"{random.choice(['Solutions', 'Technologies', 'Group', 'Systems', 'Dynamics', 'Corp', 'Ltd'])}",
            "industry": random.choice(INDUSTRIES),
            "account_type": np.random.choice(ACCOUNT_TYPES, p=[0.5, 0.3, 0.15, 0.05]),
            "annual_revenue": round(random.uniform(500_000, 50_000_000), 2),
            "number_of_employees": random.randint(10, 10_000),
            "country": random.choice(COUNTRIES),
            "created_date": created.date(),
            "last_modified_date": (created + timedelta(days=random.randint(1, 200))).date(),
            "is_active": random.choices([True, False], weights=[0.9, 0.1])[0],
        })
    return pd.DataFrame(accounts)


# ── Opportunities ──────────────────────────────────────────────────────────────

def generate_opportunities(accounts_df, n=N_OPPORTUNITIES):
    opps = []
    account_ids = accounts_df["account_id"].tolist()
    for _ in range(n):
        created = random_date(540, 0)
        stage = np.random.choice(OPP_STAGES, p=STAGE_PROBABILITIES)
        amount = round(random.uniform(5_000, 250_000), 2)
        close_date = created + timedelta(days=random.randint(30, 180))
        is_won = stage == "Closed Won"
        is_closed = stage in ["Closed Won", "Closed Lost"]
        opps.append({
            "opportunity_id": generate_id("OPP"),
            "account_id": random.choice(account_ids),
            "opportunity_name": f"{random.choice(['Enterprise', 'SMB', 'Global', 'Premium', 'Starter'])} "
                                f"{random.choice(['Deal', 'Contract', 'Renewal', 'Expansion', 'Upsell'])} "
                                f"Q{random.randint(1,4)}/{random.randint(2024,2026)}",
            "stage_name": stage,
            "amount": amount,
            "probability": random.randint(10, 100) if not is_closed else (100 if is_won else 0),
            "close_date": close_date.date(),
            "lead_source": random.choice(LEAD_SOURCES),
            "is_won": is_won,
            "is_closed": is_closed,
            "created_date": created.date(),
            "last_modified_date": (created + timedelta(days=random.randint(1, 60))).date(),
            "fiscal_quarter": f"Q{((created.month - 1) // 3) + 1}",
            "fiscal_year": created.year,
        })
    return pd.DataFrame(opps)


# ── Leads ─────────────────────────────────────────────────────────────────────

def generate_leads(n=N_LEADS):
    leads = []
    for _ in range(n):
        created = random_date(365, 0)
        status = np.random.choice(LEAD_STATUSES, p=[0.3, 0.35, 0.25, 0.1])
        leads.append({
            "lead_id": generate_id("LED"),
            "first_name": random.choice(["James", "Sarah", "Michael", "Emma", "David",
                                         "Laura", "Chris", "Anna", "Tom", "Sophie"]),
            "last_name": random.choice(["Smith", "Johnson", "Williams", "Brown", "Jones",
                                        "Garcia", "Miller", "Davis", "Wilson", "Taylor"]),
            "company": f"{random.choice(['Tech', 'Data', 'Cloud', 'Digital', 'Smart'])} "
                       f"{random.choice(['Corp', 'Ltd', 'Inc', 'Group', 'Solutions'])}",
            "title": random.choice(["CTO", "VP Engineering", "Data Manager", "IT Director",
                                    "Head of Analytics", "CEO", "CFO", "Operations Manager"]),
            "lead_source": random.choice(LEAD_SOURCES),
            "status": status,
            "industry": random.choice(INDUSTRIES),
            "country": random.choice(COUNTRIES),
            "is_converted": status == "Converted",
            "rating": random.choice(["Hot", "Warm", "Cold"]),
            "created_date": created.date(),
            "last_modified_date": (created + timedelta(days=random.randint(1, 90))).date(),
        })
    return pd.DataFrame(leads)


# ── Activities ────────────────────────────────────────────────────────────────

def generate_activities(opportunities_df, n=N_ACTIVITIES):
    activities = []
    opp_ids = opportunities_df["opportunity_id"].tolist()
    for _ in range(n):
        activity_date = random_date(180, 0)
        activities.append({
            "activity_id": generate_id("ACT"),
            "opportunity_id": random.choice(opp_ids),
            "activity_type": random.choice(ACTIVITY_TYPES),
            "subject": random.choice(["Initial Discovery Call", "Product Demo",
                                       "Proposal Review", "Contract Discussion",
                                       "Follow-up Check-in", "Technical Deep Dive",
                                       "Executive Alignment", "Pricing Discussion"]),
            "activity_date": activity_date.date(),
            "duration_minutes": random.choice([15, 30, 45, 60, 90]),
            "outcome": random.choice(["Positive", "Neutral", "Negative", "No Response"]),
            "is_completed": random.choices([True, False], weights=[0.85, 0.15])[0],
            "created_date": activity_date.date(),
        })
    return pd.DataFrame(activities)


# ── Contacts ──────────────────────────────────────────────────────────────────

def generate_contacts(accounts_df, n=N_CONTACTS):
    contacts = []
    account_ids = accounts_df["account_id"].tolist()
    for _ in range(n):
        created = random_date(730, 0)
        contacts.append({
            "contact_id": generate_id("CON"),
            "account_id": random.choice(account_ids),
            "first_name": random.choice(["James", "Sarah", "Michael", "Emma", "David",
                                         "Laura", "Chris", "Anna", "Tom", "Sophie"]),
            "last_name": random.choice(["Smith", "Johnson", "Williams", "Brown", "Jones",
                                        "Garcia", "Miller", "Davis", "Wilson", "Taylor"]),
            "title": random.choice(["CTO", "VP Engineering", "Data Manager", "IT Director",
                                    "Head of Analytics", "CEO", "CFO", "Operations Manager"]),
            "email": f"contact_{generate_id()[:6].lower()}@example.com",
            "phone": f"+44 7{random.randint(100,999)} {random.randint(100,999)} {random.randint(1000,9999)}",
            "lead_source": random.choice(LEAD_SOURCES),
            "created_date": created.date(),
            "last_modified_date": (created + timedelta(days=random.randint(1, 200))).date(),
            "is_active": random.choices([True, False], weights=[0.92, 0.08])[0],
        })
    return pd.DataFrame(contacts)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  Salesforce Data Simulator")
    print("=" * 55)

    print("\n[1/5] Generating Accounts...")
    accounts = generate_accounts()
    print(f"      ✓ {len(accounts)} accounts generated")

    print("[2/5] Generating Opportunities...")
    opportunities = generate_opportunities(accounts)
    print(f"      ✓ {len(opportunities)} opportunities generated")

    print("[3/5] Generating Leads...")
    leads = generate_leads()
    print(f"      ✓ {len(leads)} leads generated")

    print("[4/5] Generating Activities...")
    activities = generate_activities(opportunities)
    print(f"      ✓ {len(activities)} activities generated")

    print("[5/5] Generating Contacts...")
    contacts = generate_contacts(accounts)
    print(f"      ✓ {len(contacts)} contacts generated")

    os.makedirs("data", exist_ok=True)
    accounts.to_csv("data/accounts.csv", index=False)
    opportunities.to_csv("data/opportunities.csv", index=False)
    leads.to_csv("data/leads.csv", index=False)
    activities.to_csv("data/activities.csv", index=False)
    contacts.to_csv("data/contacts.csv", index=False)

    print("\n── Summary ──────────────────────────────────────")
    closed_won = opportunities[opportunities["stage_name"] == "Closed Won"]
    closed = opportunities[opportunities["is_closed"]]
    win_rate = len(closed_won) / len(closed) * 100 if len(closed) > 0 else 0
    total_pipeline = opportunities[~opportunities["is_closed"]]["amount"].sum()
    avg_deal = opportunities["amount"].mean()
    converted = leads[leads["is_converted"]]

    print(f"  Total pipeline value:  £{total_pipeline:>12,.0f}")
    print(f"  Closed Won revenue:    £{closed_won['amount'].sum():>12,.0f}")
    print(f"  Win rate:              {win_rate:>11.1f}%")
    print(f"  Avg deal size:         £{avg_deal:>12,.0f}")
    print(f"  Lead conversion rate:  {len(converted)/len(leads)*100:>11.1f}%")
    print(f"  Active accounts:       {accounts['is_active'].sum():>12}")
    print("─" * 49)
    print("\n✓ All datasets saved to /data/")
    print("  Next: run validate_data_quality.py")


if __name__ == "__main__":
    main()
