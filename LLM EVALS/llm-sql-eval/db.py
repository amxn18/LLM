"""
Build a SQLite DB of IPL 2021-2024 from the Kaggle IPL complete dataset.
Expects matches.csv and deliveries.csv in the same folder.
Produces: ipl.db  with two linked tables: matches, deliveries
"""

import csv
import sqlite3
from datetime import datetime


MATCHES_CSV = "data/matches.csv"
DELIVERIES_CSV = "data/deliveries.csv"
DB_PATH = "data/ipl_db.sqlite3"

YEARS = {2021, 2022, 2023, 2024}


def parse_date(date_string):
    """Parse dates in commonly used CSV formats."""
    if not date_string: return None
    date_string = date_string.strip()

    try:return datetime.fromisoformat(date_string.replace("Z", "+00:00")).date()
    except ValueError: pass

    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%m-%d-%Y",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%Y/%m/%d",
    ]

    for fmt in formats:
        try: return datetime.strptime(date_string, fmt).date()
        except ValueError: continue

    return None


def create_table(cursor, table_name, columns):
    """Create SQLite table with TEXT columns."""

    column_definitions = ", ".join(f'"{col}" TEXT' for col in columns)

    cursor.execute(f'CREATE TABLE "{table_name}" ({column_definitions})')

matches_filtered = []
match_ids = set()

with open(MATCHES_CSV, "r", encoding="utf-8-sig", newline="") as file:

    reader = csv.DictReader(file)
    match_columns = reader.fieldnames

    if not match_columns or not {"id", "date"}.issubset(match_columns):
        raise ValueError("matches.csv must contain id and date columns")

    for row in reader:

        parsed_date = parse_date(row["date"])

        if parsed_date and parsed_date.year in YEARS:

            # Normalize date to ISO format
            row["date"] = parsed_date.isoformat()

            matches_filtered.append(row)
            match_ids.add(row["id"].strip())

print(f"Matches in 2021-2024: {len(matches_filtered)}")



deliveries_filtered = []

with open(DELIVERIES_CSV, "r", encoding="utf-8-sig", newline="") as file:

    reader = csv.DictReader(file)
    delivery_columns = reader.fieldnames

    if not delivery_columns or "match_id" not in delivery_columns:
        raise ValueError("deliveries.csv must contain match_id column")

    for row in reader:

        if row["match_id"].strip() in match_ids:
            deliveries_filtered.append(row)

print(f"Deliveries for those matches: {len(deliveries_filtered)}")


conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

try:

    # Replace existing tables
    cur.execute("DROP TABLE IF EXISTS matches")
    cur.execute("DROP TABLE IF EXISTS deliveries")

    # Create tables
    create_table(cur, "matches", match_columns)
    create_table(cur, "deliveries", delivery_columns)

    # Insert matches
    match_placeholders = ", ".join(["?"] * len(match_columns))
    match_query = (
        f'INSERT INTO matches VALUES ({match_placeholders})'
    )

    cur.executemany(
        match_query,
        [
            tuple(row[col] for col in match_columns)
            for row in matches_filtered
        ]
    )

    # Insert deliveries
    delivery_placeholders = ", ".join(["?"] * len(delivery_columns))
    delivery_query = (
        f'INSERT INTO deliveries VALUES ({delivery_placeholders})'
    )

    cur.executemany(
        delivery_query,
        [
            tuple(row[col] for col in delivery_columns)
            for row in deliveries_filtered
        ]
    )

    # ---------- 4. Add Indexes ----------

    cur.execute(
        "CREATE INDEX idx_deliveries_match "
        "ON deliveries(match_id)"
    )

    cur.execute(
        "CREATE INDEX idx_matches_id ON matches(id)"
    )

    conn.commit()

    # ---------- 5. Sanity Checks ----------

    print("\n--- Verification ---")

    matches_count = cur.execute(
        "SELECT COUNT(*) FROM matches"
    ).fetchone()[0]

    deliveries_count = cur.execute(
        "SELECT COUNT(*) FROM deliveries"
    ).fetchone()[0]

    print("Matches rows:", matches_count)
    print("Deliveries rows:", deliveries_count)

    # Check orphan deliveries
    orphans = cur.execute("""
        SELECT COUNT(*)
        FROM deliveries d
        LEFT JOIN matches m ON d.match_id = m.id
        WHERE m.id IS NULL
    """).fetchone()[0]

    print("Orphan deliveries (should be 0):", orphans)

    # Check date range
    date_range = cur.execute("""
        SELECT MIN(date), MAX(date)
        FROM matches
    """).fetchone()

    print("Date range:", date_range)

    print(f"\nDone. Wrote {DB_PATH}")

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()
