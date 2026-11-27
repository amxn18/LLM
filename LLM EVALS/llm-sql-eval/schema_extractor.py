
import sqlite3

# ---------- Configuration ----------

DB_PATH = "ipl_db.sqlite3"
SCHEMA_OUT = "schema.sql"

RENAME = False
RENAMED_DB_PATH = "ipl_eval.db"
RENAMED_SCHEMA_OUT = "schema_renamed.sql"


# ---------- Helper Functions ----------

def quote_identifier(name):
    """Safely quote SQLite table and column names."""
    return '"' + name.replace('"', '""') + '"'


def get_tables(conn):
    cur = conn.cursor()

    return [
        row[0]
        for row in cur.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()
    ]


def get_create_statements(db_path):
    """Return CREATE TABLE statements."""

    conn = sqlite3.connect(db_path)

    try:
        cur = conn.cursor()
        tables = get_tables(conn)

        ddls = {}

        for table in tables:
            ddl = cur.execute(
                """
                SELECT sql
                FROM sqlite_master
                WHERE type = 'table' AND name = ?
                """,
                (table,)
            ).fetchone()[0]

            ddls[table] = ddl

        return ddls

    finally:
        conn.close()


# ---------- Save Schema ----------

def save_schema(db_path, out_path):

    ddls = get_create_statements(db_path)

    with open(out_path, "w", encoding="utf-8") as file:

        file.write("-- Schema for Text-to-SQL generation prompt\n")
        file.write(f"-- Source DB: {db_path}\n\n")

        for table, ddl in ddls.items():

            file.write(ddl.strip())
            file.write(";\n\n")

    print(f"Saved schema ({len(ddls)} tables) -> {out_path}")

    return out_path


# ---------- Display Schema ----------

def show_schema(db_path):

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    tables = get_tables(conn)

    print("=" * 70)
    print(f"SCHEMA FOR: {db_path}")
    print("=" * 70)

    for table in tables:

        quoted_table = quote_identifier(table)

        # CREATE statement
        ddl = cur.execute(
            """
            SELECT sql
            FROM sqlite_master
            WHERE type = 'table' AND name = ?
            """,
            (table,)
        ).fetchone()[0]

        print(f"\n--- CREATE statement: {table} ---")
        print(ddl)

        # Column inventory
        columns = cur.execute(
            f"PRAGMA table_info({quoted_table})"
        ).fetchall()

        print(f"\n--- Columns in {table} ({len(columns)}) ---")

        for col in columns:

            pk = " <-- PK" if col[5] else ""

            print(
                f"  {col[1]:30s} "
                f"{col[2] or 'TEXT':10s}{pk}"
            )

        # Row count
        count = cur.execute(
            f"SELECT COUNT(*) FROM {quoted_table}"
        ).fetchone()[0]

        print(f"\n--- {table}: {count} rows | 3 samples ---")

        # Sample rows
        sample = cur.execute(
            f"SELECT * FROM {quoted_table} LIMIT 3"
        ).fetchall()

        column_names = [col[1] for col in columns]

        if sample:

            print(" | ".join(column_names))
            print("-" * 100)

            for row in sample:
                print(" | ".join(str(value) for value in row))

        else:
            print("No rows found.")

        print()

    conn.close()


# ---------- Create Renamed Database ----------

def make_renamed_copy(src_db, dst_db):

    table_rename = {
        "matches": "fixtures",
        "deliveries": "ball_events",
    }

    column_rename = {
        "matches": {
            "id": "fixture_id",
            "team1": "home_side",
            "team2": "away_side",
            "winner": "winning_side",
            "player_of_match": "top_performer",
        },

        "deliveries": {
            "match_id": "fixture_id",
            "batter": "striker",
            "bowler": "bowling_player",
            "batsman_runs": "runs_off_bat",
            "total_runs": "runs_total",
        },
    }

    src = sqlite3.connect(src_db)
    dst = sqlite3.connect(dst_db)

    try:

        src_tables = get_tables(src)
        src_cur = src.cursor()
        dst_cur = dst.cursor()

        for table in src_tables:

            columns = src_cur.execute(
                f"PRAGMA table_info({quote_identifier(table)})"
            ).fetchall()

            source_columns = [col[1] for col in columns]

            cmap = column_rename.get(table, {})

            new_table = table_rename.get(table, table)

            select_columns = []

            for col in source_columns:

                new_col = cmap.get(col, col)

                select_columns.append(
                    f"{quote_identifier(col)} AS "
                    f"{quote_identifier(new_col)}"
                )

            select_sql = ", ".join(select_columns)

            dst_cur.execute(
                f"DROP TABLE IF EXISTS {quote_identifier(new_table)}"
            )

            dst_cur.execute(
                f"""
                CREATE TABLE {quote_identifier(new_table)} AS
                SELECT {select_sql}
                FROM {quote_identifier(table)}
                """
            )

        # Indexes
        dst_cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_be_fixture
            ON ball_events(fixture_id)
        """)

        dst_cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_fx_id
            ON fixtures(fixture_id)
        """)

        dst.commit()

        print(f"\nWrote renamed copy -> {dst_db}")

    except Exception:

        dst.rollback()
        raise

    finally:

        src.close()
        dst.close()


# ---------- Main ----------

if __name__ == "__main__":

    # Display original schema
    show_schema(DB_PATH)

    # Save schema to disk
    save_schema(DB_PATH, SCHEMA_OUT)

    if RENAME:

        make_renamed_copy(DB_PATH, RENAMED_DB_PATH)

        print("\n" + "=" * 70)
        print("RENAMED SCHEMA")

        show_schema(RENAMED_DB_PATH)

        save_schema(
            RENAMED_DB_PATH,
            RENAMED_SCHEMA_OUT
        )
