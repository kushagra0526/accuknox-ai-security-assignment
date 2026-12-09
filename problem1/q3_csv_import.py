"""Q3: read users (name, email) from a CSV file and insert them into SQLite.

Bad rows (missing name, invalid email) are skipped and reported; an email that is
already stored is not inserted twice. Safe to re-run on the same file.
Run:  python q3_csv_import.py data/users.csv
"""
import argparse
import csv
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
# shortcut: basic shape check only, swap for a real validator if emails are ever sent to
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}")


def import_users(conn, csv_path):
    """Returns (inserted, duplicates, invalid) counts."""
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
               id    INTEGER PRIMARY KEY,
               name  TEXT NOT NULL,
               email TEXT NOT NULL UNIQUE
           )"""
    )
    inserted = duplicates = invalid = 0
    # utf-8-sig strips the BOM Excel adds when saving CSV
    with open(csv_path, newline="", encoding="utf-8-sig") as f, conn:
        reader = csv.DictReader(f)
        if not {"name", "email"} <= set(reader.fieldnames or []):
            raise SystemExit(f"CSV needs 'name' and 'email' columns, got {reader.fieldnames}")
        for line_no, row in enumerate(reader, start=2):
            name = (row["name"] or "").strip()
            email = (row["email"] or "").strip().lower()
            if not name or not EMAIL_RE.fullmatch(email):
                print(f"  line {line_no}: skipped, bad name/email -> {row}")
                invalid += 1
                continue
            cur = conn.execute(
                "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", (name, email)
            )
            if cur.rowcount:
                inserted += 1
            else:
                print(f"  line {line_no}: skipped, {email} already exists")
                duplicates += 1
    return inserted, duplicates, invalid


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv", nargs="?", default=str(HERE / "data" / "users.csv"))
    ap.add_argument("--db", default=str(HERE / "users.db"))
    args = ap.parse_args()

    with sqlite3.connect(args.db) as conn:
        inserted, dupes, bad = import_users(conn, args.csv)
        total = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        print(f"\nInserted {inserted}, duplicates {dupes}, invalid {bad}. Table now has {total} users.")
        for row in conn.execute("SELECT id, name, email FROM users ORDER BY id"):
            print(f"  {row[0]:>3}  {row[1]:<20} {row[2]}")


if __name__ == "__main__":
    main()
