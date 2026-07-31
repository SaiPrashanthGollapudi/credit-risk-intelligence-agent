# Credit Risk Data Generation Rules

# Credit Risk Data Generation Rules

This document describes the synthetic data generation approach used by the project.

## Customer generation
- The project generates 10,000 synthetic customers with realistic Indian names, cities, occupations, and income profiles.
- Each customer is assigned demographic attributes such as age, gender, marital status, state, and bureau score.
- Application and customer-since dates are sampled to resemble real-world onboarding timelines.

## Credit account generation
- Each customer can receive between 1 and 5 credit accounts.
- Accounts include loan type, lender type, sanctioned amount, outstanding balance, EMI, interest rate, utilization, and DPD values.
- Account statuses are simulated as Active or Closed, with a mix of healthy and delinquent profiles.

## Model dataset creation
- Customer-level and account-level information are aggregated into a model-ready dataset.
- Core bureau-style variables are derived from account balances, utilization, and delinquency history.
- Additional feature families such as NCTUV, DataX, and TeleTrack are generated to support credit risk analytics and demos.

## Target variable
- The synthetic target variable, bad_flag, is derived from a risk score that combines bureau score, utilization, delinquency, and recent inquiries.
- Higher risk scores map to a default-flag value of 1, while lower-risk customers receive 0.

