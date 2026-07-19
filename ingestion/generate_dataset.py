import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

# -----------------------------
# Configuration
# -----------------------------
NUM_CUSTOMERS = 10000
RANDOM_SEED = 42

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

fake = Faker("en_IN")
Faker.seed(RANDOM_SEED)

# -----------------------------
# Output Folder
# -----------------------------
OUTPUT_DIR = Path("data/csv")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------
# Master Data
# -----------------------------
STATES = [
    "Karnataka",
    "Maharashtra",
    "Telangana",
    "Tamil Nadu",
    "Delhi",
    "Gujarat",
    "West Bengal",
    "Uttar Pradesh"
]

CITIES = {
    "Karnataka": ["Bengaluru", "Mysuru"],
    "Maharashtra": ["Mumbai", "Pune"],
    "Telangana": ["Hyderabad", "Warangal"],
    "Tamil Nadu": ["Chennai", "Coimbatore"],
    "Delhi": ["New Delhi"],
    "Gujarat": ["Ahmedabad", "Surat"],
    "West Bengal": ["Kolkata"],
    "Uttar Pradesh": ["Lucknow", "Noida"]
}

OCCUPATIONS = [
    "Software Engineer",
    "Doctor",
    "Teacher",
    "Business Owner",
    "Government Employee",
    "Accountant",
    "Sales Executive",
    "Student"
]

EMPLOYMENT = [
    "Salaried",
    "Self-Employed",
    "Business",
    "Student"
]

# -----------------------------
# Generate Customers
# -----------------------------
customers = []

for customer_id in range(100001, 100001 + NUM_CUSTOMERS):

    state = random.choice(STATES)
    city = random.choice(CITIES[state])

    customer_since = fake.date_between(
        start_date="-15y",
        end_date="-1y"
    )

    application_date = fake.date_between(
        start_date="-365d",
        end_date="today"
    )

    customers.append({

        "customer_id": customer_id,

        "customer_name": fake.name(),

        "age": random.randint(21, 70),

        "gender": random.choice(["Male", "Female"]),

        "marital_status": random.choice(
            ["Single", "Married"]
        ),

        "city": city,

        "state": state,

        "occupation": random.choice(OCCUPATIONS),

        "employment_type": random.choice(EMPLOYMENT),

        "annual_income": round(
            np.random.lognormal(
                mean=13.4,
                sigma=0.45
            ),
            2
        ),

        "bureau_score": random.randint(300, 900),

        "customer_since": customer_since,

        "application_date": application_date

    })

customers_df = pd.DataFrame(customers)

customers_df.to_csv(
    OUTPUT_DIR / "customers.csv",
    index=False
)

print(customers_df.head())

print("\nCustomers Generated:", len(customers_df))

#----------------------------------------------------------------------

# -----------------------------
# Generate Credit Accounts
# -----------------------------

LOAN_TYPES = [
    "Home Loan",
    "Personal Loan",
    "Auto Loan",
    "Credit Card",
    "Consumer Durable Loan"
]

LENDER_TYPES = [
    "Public Bank",
    "Private Bank",
    "NBFC"
]

ACCOUNT_STATUS = [
    "Active",
    "Closed"
]

credit_accounts = []

account_id = 500001

for _, customer in customers_df.iterrows():

    num_accounts = random.randint(1, 5)

    for _ in range(num_accounts):

        sanctioned_amount = random.choice([
            50000,
            100000,
            200000,
            500000,
            1000000,
            2500000
        ])

        outstanding_balance = round(
            sanctioned_amount * random.uniform(0.05, 1.00),
            2
        )

        utilization = round(
            (outstanding_balance / sanctioned_amount) * 100,
            2
        )

        credit_accounts.append({

            "account_id": account_id,

            "customer_id": customer["customer_id"],

            "loan_type": random.choice(LOAN_TYPES),

            "lender_type": random.choice(LENDER_TYPES),

            "sanctioned_amount": sanctioned_amount,

            "outstanding_balance": outstanding_balance,

            "emi": round(
                sanctioned_amount * 0.02,
                2
            ),

            "interest_rate": round(
                random.uniform(8.5, 24.0),
                2
            ),

            "utilization": utilization,

            "dpd": random.choice(
                [0]*75 +
                [30]*10 +
                [60]*7 +
                [90]*5 +
                [120]*2 +
                [180]
            ),

            "account_status": random.choice(ACCOUNT_STATUS),

            "opened_date": fake.date_between(
                start_date="-10y",
                end_date="-30d"
            ),

            "closed_date": None

        })

        account_id += 1

credit_accounts_df = pd.DataFrame(credit_accounts)

credit_accounts_df.to_csv(
    OUTPUT_DIR / "credit_accounts.csv",
    index=False
)

print(credit_accounts_df.head())

print("\nCredit Accounts Generated:", len(credit_accounts_df))

#----------------------------------------------------------------------

# -----------------------------
# Aggregate Credit Accounts
# -----------------------------

account_summary = (
    credit_accounts_df
    .groupby("customer_id")
    .agg(
        core_total_trades=("account_id", "count"),
        core_active_trades=("account_status", lambda x: (x == "Active").sum()),
        core_max_dpd_12m=("dpd", "max"),
        total_sanctioned=("sanctioned_amount", "sum"),
        total_outstanding=("outstanding_balance", "sum"),
        core_oldest_trade_age=("opened_date", "min"),
    )
    .reset_index()
)

account_summary["core_utilization"] = (
    account_summary["total_outstanding"]
    / account_summary["total_sanctioned"]
) * 100

print(account_summary.head())

# -----------------------------
# Create Base Model Dataset
# -----------------------------

model_dataset_df = customers_df.merge(
    account_summary,
    on="customer_id",
    how="left"
)

# Trade age in months
today = pd.Timestamp.today()

model_dataset_df["core_oldest_trade_age"] = (
    (today - pd.to_datetime(model_dataset_df["core_oldest_trade_age"]))
    .dt.days // 30
)

# Average account age
model_dataset_df["core_avg_account_age"] = (
    model_dataset_df["core_oldest_trade_age"]
    / model_dataset_df["core_total_trades"]
).round(0)

# Revolving Balance (Credit Card only)
revolving = (
    credit_accounts_df[
        credit_accounts_df["loan_type"] == "Credit Card"
    ]
    .groupby("customer_id")["outstanding_balance"]
    .sum()
)

model_dataset_df["core_revolving_balance"] = (
    model_dataset_df["customer_id"]
    .map(revolving)
    .fillna(0)
)

# Installment Balance (Non Credit Card)
installment = (
    credit_accounts_df[
        credit_accounts_df["loan_type"] != "Credit Card"
    ]
    .groupby("customer_id")["outstanding_balance"]
    .sum()
)

model_dataset_df["core_installment_balance"] = (
    model_dataset_df["customer_id"]
    .map(installment)
    .fillna(0)
)

print(model_dataset_df.head())

# -----------------------------
# Complete CoreV2 Variables
# -----------------------------

# Already available:
# core_bureau_score  -> bureau_score
# core_total_trades
# core_active_trades
# core_utilization
# core_oldest_trade_age
# core_avg_account_age
# core_revolving_balance
# core_installment_balance
# core_max_dpd_12m

model_dataset_df.rename(
    columns={
        "bureau_score": "core_bureau_score"
    },
    inplace=True
)

# Recent inquiries
model_dataset_df["core_recent_inquiries_6m"] = np.where(
    model_dataset_df["core_bureau_score"] >= 750,
    np.random.poisson(1, len(model_dataset_df)),
    np.where(
        model_dataset_df["core_bureau_score"] >= 650,
        np.random.poisson(2, len(model_dataset_df)),
        np.random.poisson(5, len(model_dataset_df))
    )
)

print(
    model_dataset_df[
        [
            "customer_id",
            "core_bureau_score",
            "core_total_trades",
            "core_active_trades",
            "core_utilization",
            "core_recent_inquiries_6m",
            "core_oldest_trade_age",
            "core_avg_account_age",
            "core_revolving_balance",
            "core_installment_balance",
            "core_max_dpd_12m"
        ]
    ].head()
)

# -----------------------------
# Generate NCTUV Variables
# -----------------------------

model_dataset_df["nctuv_telecom_accounts"] = np.minimum(
    model_dataset_df["core_total_trades"],
    np.random.randint(0, 6, len(model_dataset_df))
)

model_dataset_df["nctuv_utility_accounts"] = np.random.randint(
    1, 5, len(model_dataset_df)
)

model_dataset_df["nctuv_disconnect_count"] = np.where(
    model_dataset_df["core_max_dpd_12m"] >= 90,
    np.random.randint(1, 4, len(model_dataset_df)),
    0
)

model_dataset_df["nctuv_avg_payment_ratio"] = (
    100 - model_dataset_df["core_utilization"] * 0.40
).clip(50, 100).round(2)

model_dataset_df["nctuv_late_payments"] = (
    model_dataset_df["core_max_dpd_12m"] / 30
).astype(int)

model_dataset_df["nctuv_recent_inquiries"] = (
    model_dataset_df["core_recent_inquiries_6m"] +
    np.random.randint(0, 3, len(model_dataset_df))
)

model_dataset_df["nctuv_oldest_account_age"] = (
    model_dataset_df["core_oldest_trade_age"] *
    np.random.uniform(0.7, 1.0, len(model_dataset_df))
).round()

model_dataset_df["nctuv_avg_balance"] = (
    model_dataset_df["core_revolving_balance"] * 0.20
).round(2)

model_dataset_df["nctuv_payment_consistency"] = (
    100 - model_dataset_df["nctuv_late_payments"] * 10
).clip(40, 100)

model_dataset_df["nctuv_utilization"] = (
    model_dataset_df["core_utilization"] *
    np.random.uniform(0.85, 1.05, len(model_dataset_df))
).clip(0, 100).round(2)

print(model_dataset_df.head())

# -----------------------------
# Generate DataX Variables
# -----------------------------

model_dataset_df["datax_specialty_accounts"] = np.random.randint(
    0, 4, len(model_dataset_df)
)

model_dataset_df["datax_payday_loans"] = np.where(
    model_dataset_df["core_bureau_score"] < 600,
    np.random.randint(1, 4, len(model_dataset_df)),
    np.random.randint(0, 2, len(model_dataset_df))
)

model_dataset_df["datax_installment_loans"] = (
    model_dataset_df["core_total_trades"] -
    np.random.randint(0, 2, len(model_dataset_df))
).clip(lower=0)

model_dataset_df["datax_recent_inquiries"] = (
    model_dataset_df["core_recent_inquiries_6m"] +
    np.random.randint(0, 2, len(model_dataset_df))
)

model_dataset_df["datax_avg_balance"] = (
    model_dataset_df["core_installment_balance"] * 0.35
).round(2)

model_dataset_df["datax_max_dpd"] = model_dataset_df["core_max_dpd_12m"]

model_dataset_df["datax_chargeoffs"] = np.where(
    model_dataset_df["core_max_dpd_12m"] >= 120,
    1,
    0
)

model_dataset_df["datax_utilization"] = (
    model_dataset_df["core_utilization"] *
    np.random.uniform(0.9, 1.1, len(model_dataset_df))
).clip(0,100).round(2)

model_dataset_df["datax_open_accounts"] = model_dataset_df["core_active_trades"]

model_dataset_df["datax_closed_accounts"] = (
    model_dataset_df["core_total_trades"] -
    model_dataset_df["core_active_trades"]
)

print(model_dataset_df.head())

# -----------------------------
# Generate TeleTrack Variables
# -----------------------------

model_dataset_df["teletrack_accounts"] = (
    model_dataset_df["core_total_trades"] +
    np.random.randint(0, 2, len(model_dataset_df))
)

model_dataset_df["teletrack_defaults"] = np.where(
    model_dataset_df["core_max_dpd_12m"] >= 90,
    1,
    0
)

model_dataset_df["teletrack_recent_inquiries"] = (
    model_dataset_df["core_recent_inquiries_6m"] +
    np.random.randint(0, 2, len(model_dataset_df))
)

model_dataset_df["teletrack_payment_score"] = (
    model_dataset_df["core_bureau_score"] *
    np.random.uniform(0.90,1.00,len(model_dataset_df))
).round()

model_dataset_df["teletrack_avg_balance"] = (
    model_dataset_df["core_revolving_balance"] * 0.30
).round(2)

model_dataset_df["teletrack_utilization"] = (
    model_dataset_df["core_utilization"] *
    np.random.uniform(0.90,1.10,len(model_dataset_df))
).clip(0,100).round(2)

model_dataset_df["teletrack_max_dpd"] = (
    model_dataset_df["core_max_dpd_12m"]
)

model_dataset_df["teletrack_open_accounts"] = (
    model_dataset_df["core_active_trades"]
)

model_dataset_df["teletrack_closed_accounts"] = (
    model_dataset_df["core_total_trades"] -
    model_dataset_df["core_active_trades"]
)

model_dataset_df["teletrack_oldest_account_age"] = (
    model_dataset_df["core_oldest_trade_age"]
)

print(model_dataset_df.head())


# -----------------------------
# Risk Score
# -----------------------------

model_dataset_df["risk_score"] = (
    (900 - model_dataset_df["core_bureau_score"]) * 0.10 +
    model_dataset_df["core_utilization"] * 0.30 +
    model_dataset_df["core_max_dpd_12m"] * 0.20 +
    model_dataset_df["core_recent_inquiries_6m"] * 2
).round(2)

model_dataset_df["bad_flag"] = np.where(
    model_dataset_df["risk_score"] >= 55,
    1,
    0
)

model_dataset_df.to_csv(
    OUTPUT_DIR / "model_dataset.csv",
    index=False
)

print("\nModel Dataset Generated:", len(model_dataset_df))
print(model_dataset_df.head())

