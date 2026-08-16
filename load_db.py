"""
Loads restaurant_sales.csv into a local SQLite database (insta_bites.db).

Run this any time you pull fresh code on a new machine, or after
regenerating the CSV with generate_data.py. The .db file itself is NOT
pushed to GitHub (see .gitignore) -- it's cheap to rebuild locally.

Usage:
    python load_db.py
"""

import sqlite3
import pandas as pd

CSV_PATH = "restaurant_sales.csv"
DB_PATH = "insta_bites.db"
TABLE_NAME = "sales"

def main():
    df = pd.read_csv(CSV_PATH)

    conn = sqlite3.connect(DB_PATH)
    df.to_sql(TABLE_NAME, conn, if_exists="replace", index=False)

    # quick sanity check
    check = pd.read_sql(f"SELECT COUNT(*) AS row_count FROM {TABLE_NAME}", conn)
    print(f"Loaded {check.row_count.iloc[0]:,} rows into {DB_PATH} (table: {TABLE_NAME})")

    conn.close()

if __name__ == "__main__":
    main()
