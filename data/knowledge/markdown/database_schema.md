# Credit Risk Database Schema

# Credit Risk Intelligence Agent - Database Schema

## Database

DuckDB

---

# Table 1: customers

Purpose:
Stores customer demographic and bureau profile.

Primary Key:
customer_id

Columns:

customer_id
customer_name
age
gender
marital_status
city
state
occupation
employment_type
annual_income
bureau_score
customer_since
application_date

---

# Table 2: credit_accounts

Purpose:
Stores customer loan/tradeline information.

Primary Key:
account_id

Foreign Key:
customer_id

Columns:

account_id
customer_id
loan_type
lender_type
sanctioned_amount
outstanding_balance
emi
interest_rate
utilization
dpd
account_status
opened_date
closed_date

---

# Table 3: model_dataset

Purpose:
Stores model-ready data for analytics and AI.

Primary Key:
customer_id

Columns:

customer_id

bad_flag

CoreV2 (10)

NCTUV (10)

DataX (10)

TeleTrack (10)
