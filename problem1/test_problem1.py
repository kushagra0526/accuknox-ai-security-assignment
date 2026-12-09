"""Offline checks for Q1-Q3. Run: python -m unittest -v"""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from statistics import mean

from q1_books import parse_books, save_books
from q2_scores import clean_scores
from q3_csv_import import import_users


class TestBooks(unittest.TestCase):
    def test_parse_and_dedupe(self):
        payload = {"docs": [
            {"title": "Fluent Python", "author_name": ["Luciano Ramalho"], "first_publish_year": 2014},
            {"title": "", "author_name": ["Nobody"]},       # no title -> dropped
            {"title": "Anonymous Notes"},                     # no author -> "Unknown"
        ]}
        rows = parse_books(payload)
        self.assertEqual(rows, [("Fluent Python", "Luciano Ramalho", 2014), ("Anonymous Notes", "Unknown", None)])
        conn = sqlite3.connect(":memory:")
        self.assertEqual(save_books(conn, rows), 2)
        self.assertEqual(save_books(conn, rows), 0)  # second run adds nothing


class TestScores(unittest.TestCase):
    def test_invalid_records_skipped(self):
        records = [{"name": "A", "score": 80}, {"name": "B", "score": 60},
                   {"name": "C", "score": "absent"}, {"name": "D", "score": 104},
                   {"name": "", "score": 50}, {"name": "E", "score": True}]
        good = clean_scores(records)
        self.assertEqual(good, [("A", 80.0), ("B", 60.0)])
        self.assertEqual(mean(s for _, s in good), 70.0)


class TestCsvImport(unittest.TestCase):
    def test_import_counts(self):
        csv_text = ("﻿name,email\nAsha,asha@example.com\nBad,not-an-email\n"
                    ",x@example.com\nAsha Again,ASHA@example.com\nRavi,ravi@example.org\n")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "u.csv"
            path.write_text(csv_text, encoding="utf-8")
            conn = sqlite3.connect(":memory:")
            self.assertEqual(import_users(conn, path), (2, 1, 2))
            self.assertEqual(import_users(conn, path), (0, 3, 2))  # re-run is a no-op
            conn.close()


if __name__ == "__main__":
    unittest.main()
