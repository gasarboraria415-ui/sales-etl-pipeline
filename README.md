# Sales Data ETL Pipeline

A real, working **ETL (Extract, Transform, Load)** pipeline built with **Python, Pandas and SQL (SQLite)**.

This project simulates a common business scenario: a company exports its raw e-commerce sales data into a messy CSV file (missing values, inconsistent date formats, blank fields — all realistic data-quality issues). This pipeline cleans, transforms, and loads that data into a relational database, then runs a SQL query to generate a business report.

Built as hands-on practice for the **IBM Data Engineering Professional Certificate (Coursera)**.

## What it does

1. **Extract** — Reads raw sales data from `raw_sales_data.csv`.
2. **Transform** —
   - Removes rows with missing customer names
   - Fixes inconsistent date formats (`2026/01/12` → `2026-01-12`)
   - Fills missing prices using the median price per product
   - Calculates total order value
   - Flags cancelled/refunded orders so they're excluded from revenue
   - Standardizes text formatting
3. **Load** — Writes the clean dataset into a real SQLite database (`sales_data.db`).
4. **Report** — Runs a SQL `GROUP BY` query to summarize revenue by country and product category, and exports it to `sales_report.csv`.

## How to run it

```bash
pip install pandas
python etl_pipeline.py
```

The script prints each pipeline step to the console and generates two output files:
- `sales_data.db` — SQLite database with the cleaned data
- `sales_report.csv` — Summary report (revenue by country & category)

## Tech stack

- **Python** (pandas)
- **SQL** (SQLite)
- **ETL design patterns**: extract/transform/load separation, data validation, idempotent loads (`if_exists="replace"`)

## Why this project

Real client data is never clean. This project demonstrates the core skill every Data Engineer needs: turning messy, real-world data into a trustworthy, query-ready dataset — end to end, with no external dependencies or mocked results.

---
**Gisela Andrea Sarboraria** — Data Engineering (IBM Professional Certificate, in progress)
