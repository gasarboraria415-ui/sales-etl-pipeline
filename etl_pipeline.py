"""
ETL Pipeline: Sales Data Processing
------------------------------------
Author: Gisela Andrea Sarboraria
Description:
    A real, working ETL (Extract, Transform, Load) pipeline built with
    Python, Pandas and SQLite. It reads raw e-commerce sales data from a
    CSV file (which contains common real-world data quality issues:
    missing values, inconsistent date formats, blank fields), cleans and
    transforms it, loads it into a SQL database, and produces a summary
    report.

    This project was built as part of my hands-on practice for the
    IBM Data Engineering Professional Certificate (Coursera).

Usage:
    python etl_pipeline.py
"""

import sqlite3
import pandas as pd
from pathlib import Path

# -------------------------------------------------------------------
# CONFIG
# -------------------------------------------------------------------
BASE_DIR = Path(__file__).parent
RAW_CSV_PATH = BASE_DIR / "raw_sales_data.csv"
DB_PATH = BASE_DIR / "sales_data.db"
REPORT_PATH = BASE_DIR / "sales_report.csv"


# -------------------------------------------------------------------
# EXTRACT
# -------------------------------------------------------------------
def extract(csv_path: Path) -> pd.DataFrame:
    """Reads the raw CSV file into a DataFrame."""
    print(f"[EXTRACT] Reading raw data from {csv_path.name} ...")
    df = pd.read_csv(csv_path)
    print(f"[EXTRACT] {len(df)} rows loaded.")
    return df


# -------------------------------------------------------------------
# TRANSFORM
# -------------------------------------------------------------------
def transform(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans and transforms the raw sales data."""
    print("[TRANSFORM] Cleaning data...")

    df = df.copy()

    # 1. Normalize blank/whitespace-only customer names to NaN, then drop rows without a customer
    df["customer_name"] = df["customer_name"].astype(str).str.strip()
    df["customer_name"] = df["customer_name"].replace("", pd.NA)
    rows_before = len(df)
    df = df.dropna(subset=["customer_name"])
    print(f"[TRANSFORM] Removed {rows_before - len(df)} rows with missing customer name.")

    # 2. Fix inconsistent date formats (some rows use '/' instead of '-')
    df["order_date"] = df["order_date"].str.replace("/", "-", regex=False)
    df["order_date"] = pd.to_datetime(df["order_date"], format="%Y-%m-%d")

    # 3. Handle missing unit_price: fill with the median price for that product
    df["unit_price"] = df.groupby("product")["unit_price"].transform(
        lambda x: x.fillna(x.median())
    )

    # 4. Create calculated column: total order value
    df["total_value"] = (df["quantity"] * df["unit_price"]).round(2)

    # 5. Exclude cancelled/refunded orders from revenue calculations
    df["is_valid_sale"] = ~df["status"].isin(["cancelled", "refunded"])

    # 6. Standardize category text
    df["category"] = df["category"].str.title()

    print(f"[TRANSFORM] Final clean dataset: {len(df)} rows.")
    return df


# -------------------------------------------------------------------
# LOAD
# -------------------------------------------------------------------
def load(df: pd.DataFrame, db_path: Path) -> None:
    """Loads the clean DataFrame into a real SQLite database."""
    print(f"[LOAD] Writing data into SQLite database: {db_path.name} ...")
    conn = sqlite3.connect(db_path)
    try:
        df.to_sql("sales", conn, if_exists="replace", index=False)
        conn.commit()
        # quick sanity check: read back the row count from the DB itself
        count = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
        print(f"[LOAD] {count} rows confirmed inside the database.")
    finally:
        conn.close()


# -------------------------------------------------------------------
# REPORT
# -------------------------------------------------------------------
def generate_report(db_path: Path, report_path: Path) -> pd.DataFrame:
    """Runs a real SQL query against the database to build a summary report."""
    print("[REPORT] Running SQL aggregation query...")
    conn = sqlite3.connect(db_path)
    try:
        query = """
            SELECT
                country,
                category,
                COUNT(*) AS num_orders,
                ROUND(SUM(total_value), 2) AS total_revenue
            FROM sales
            WHERE is_valid_sale = 1
            GROUP BY country, category
            ORDER BY total_revenue DESC;
        """
        report_df = pd.read_sql_query(query, conn)
    finally:
        conn.close()

    report_df.to_csv(report_path, index=False)
    print(f"[REPORT] Report saved to {report_path.name}")
    return report_df


# -------------------------------------------------------------------
# MAIN
# -------------------------------------------------------------------
def main():
    print("=" * 60)
    print("ETL PIPELINE — Sales Data Processing")
    print("=" * 60)

    raw_df = extract(RAW_CSV_PATH)
    clean_df = transform(raw_df)
    load(clean_df, DB_PATH)
    report_df = generate_report(DB_PATH, REPORT_PATH)

    print("\nTop revenue by country & category:")
    print(report_df.to_string(index=False))

    print("\n" + "=" * 60)
    print("PIPELINE FINISHED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()
