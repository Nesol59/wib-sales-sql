import sqlite3
import unittest
from datetime import date

from report import database, periods, read_sql


class SalesTests(unittest.TestCase):
    def setUp(self):
        self.db = database(demo=True)
        self.addCleanup(self.db.close)
        self.params = periods(2025, date(2026, 3, 31))

    def rows(self, query):
        return self.db.execute(read_sql(query), self.params).fetchall()

    def test_invalid_dates(self):
        for value in ("", "2025-02-30", "2025-02-29", "2025-13-01",
                      "2025-03-1", "2025-04-01 12:00:00", None):
            with self.subTest(value=value), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute("INSERT INTO Purchases VALUES (12,1,104,?)", (value,))
        self.db.execute("INSERT INTO Purchases VALUES (12,1,104,'2024-02-29')")
        self.assertEqual(self.rows("d_top")[0][1], 800)

    def test_price_after_sale(self):
        for sql in ("UPDATE Items SET price=1 WHERE itemId=104",
                    "INSERT OR REPLACE INTO Items VALUES (104,1)"):
            with self.subTest(sql=sql), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(sql)
        self.assertEqual(self.rows("d_top")[0], (104, 800, 39.02))

    def test_price_before_sale(self):
        self.db.execute("INSERT INTO Items VALUES (106,0)")
        self.db.execute("UPDATE Items SET price=1050 WHERE itemId=106")
        self.assertEqual(self.db.execute(
            "SELECT price FROM Items WHERE itemId=106").fetchone(), (1050,))
