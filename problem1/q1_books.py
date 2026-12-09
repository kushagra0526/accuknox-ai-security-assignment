"""Q1: fetch books from a public REST API, store them in SQLite, then display them.

API used: Open Library search (https://openlibrary.org/search.json), free, no key.
Run:  python q1_books.py --query "machine learning" --limit 15
"""
import argparse
import sqlite3
from pathlib import Path

import requests

API_URL = "https://openlibrary.org/search.json"
HERE = Path(__file__).parent


def parse_books(payload):
    """Turn the API's JSON into (title, author, year) rows. Rows without a title are dropped."""
    rows = []
    for doc in payload.get("docs", []):
        title = (doc.get("title") or "").strip()
        if not title:
            continue
        # dict.fromkeys drops repeated names (the API sometimes lists an author twice)
        author = ", ".join(dict.fromkeys(doc.get("author_name") or [])) or "Unknown"
        year = doc.get("first_publish_year")
        rows.append((title, author, year if isinstance(year, int) else None))
    return rows


def fetch_books(query, limit):
    resp = requests.get(
        API_URL,
        params={"q": query, "limit": limit, "fields": "title,author_name,first_publish_year"},
        timeout=15,
    )
    resp.raise_for_status()
    return parse_books(resp.json())


def save_books(conn, rows):
    """Insert rows, skipping ones already stored. Returns how many were new."""
    conn.execute(
        """CREATE TABLE IF NOT EXISTS books (
               id     INTEGER PRIMARY KEY,
               title  TEXT NOT NULL,
               author TEXT NOT NULL,
               year   INTEGER,
               UNIQUE (title, author)
           )"""
    )
    with conn:  # one transaction: all rows land or none do
        cur = conn.executemany(
            "INSERT OR IGNORE INTO books (title, author, year) VALUES (?, ?, ?)", rows
        )
    return cur.rowcount


def show_books(conn):
    rows = conn.execute(
        "SELECT title, author, year FROM books ORDER BY year IS NULL, year"
    ).fetchall()
    print(f"\n{'Year':<6} {'Title':<45} Author")
    print("-" * 90)
    for title, author, year in rows:
        print(f"{year or '----':<6} {title[:44]:<45} {author[:38]}")
    print(f"\n{len(rows)} books in the database.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--query", default="python programming")
    ap.add_argument("--limit", type=int, default=15)
    ap.add_argument("--db", default=str(HERE / "books.db"))
    args = ap.parse_args()

    rows = fetch_books(args.query, args.limit)
    with sqlite3.connect(args.db) as conn:
        added = save_books(conn, rows)
        print(f"Fetched {len(rows)} books for '{args.query}', {added} new rows saved to {args.db}")
        show_books(conn)


if __name__ == "__main__":
    main()
