from pathlib import Path

import duckdb
import pandas as pd

# -------------------------------------------------
# Paths
# -------------------------------------------------

DATA_DIR = Path("data")
CSV_FOLDER = DATA_DIR / "csv"
DB_FOLDER = DATA_DIR / "duckdb"

DB_FOLDER.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_FOLDER / "credit_risk.db"

# -------------------------------------------------
# Read CSV Files
# -------------------------------------------------

customers_df = pd.read_csv(CSV_FOLDER / "customers.csv")
credit_accounts_df = pd.read_csv(CSV_FOLDER / "credit_accounts.csv")
model_dataset_df = pd.read_csv(CSV_FOLDER / "model_dataset.csv")

# -------------------------------------------------
# Connect to DuckDB
# -------------------------------------------------

conn = duckdb.connect(str(DB_PATH))

# -------------------------------------------------
# Register DataFrames
# -------------------------------------------------

conn.register("customers_df", customers_df)
conn.register("credit_accounts_df", credit_accounts_df)
conn.register("model_dataset_df", model_dataset_df)

# -------------------------------------------------
# Create Tables
# -------------------------------------------------

conn.execute("""
CREATE OR REPLACE TABLE customers AS
SELECT * FROM customers_df
""")

conn.execute("""
CREATE OR REPLACE TABLE credit_accounts AS
SELECT * FROM credit_accounts_df
""")

conn.execute("""
CREATE OR REPLACE TABLE model_dataset AS
SELECT * FROM model_dataset_df
""")

# -------------------------------------------------
# Validate
# -------------------------------------------------

print("Customers:",
      conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0])

print("Credit Accounts:",
      conn.execute("SELECT COUNT(*) FROM credit_accounts").fetchone()[0])

print("Model Dataset:",
      conn.execute("SELECT COUNT(*) FROM model_dataset").fetchone()[0])

# -------------------------------------------------
# Close
# -------------------------------------------------

conn.close()

print("\nDuckDB database created successfully.")