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

    def test_ties(self):
        self.db.execute("DELETE FROM Purchases")
        self.db.execute("UPDATE Items SET price=10000")
        for k in range(4):
            self.db.execute("INSERT INTO Purchases VALUES (?,4,?,?)",
                            (k, 104-k, f"2025-{k+4:02d}-01"))
        self.assertEqual(self.rows("d_top"), [(i, 100, 25) for i in (101, 102, 103)])
        self.assertEqual(self.rows("c_leader"), [(i, 100) for i in range(101, 105)])
        self.assertEqual(len(self.rows("b_peak")), 4)

    def test_averages(self):
        # 600 / (3 × 12) и 700 / (2 × 12). Активных пар пользователь-месяц 2 и 3.
        self.assertEqual(self.rows("a_spending"), [
            ("18–25", 3, 16.67, 300), ("26–35", 2, 29.17, 233.33)])

    def test_peak_includes_age_35(self):
        self.assertEqual(self.rows("b_peak"), [("2025-03", 700)])

    def test_annual_shares(self):
        self.assertEqual(self.rows("d_top"), [
            (104, 800, 39.02), (103, 600, 29.27), (102, 400, 19.51)])
        self.params = periods(2024, date(2026, 3, 31))
        self.assertEqual(self.rows("d_top"), [(104, 400, 100)])

    def test_rolling_dates(self):
        self.assertEqual(self.rows("c_leader"), [(104, 400)])
        self.db.executemany("INSERT INTO Purchases VALUES (?,1,103,?)", [
            (12, "2025-03-31"), (13, "2025-04-01"),
            (14, "2026-03-31"), (15, "2026-04-01")])
        self.assertEqual(self.rows("c_leader"), [(103, 900)])
        self.assertEqual(periods(2024, date(2024, 2, 29))["since"], "2023-03-01")

    def test_no_purchases_and_no_users(self):
        self.db.execute("DELETE FROM Purchases")
        self.assertEqual(self.rows("a_spending"), [
            ("18–25", 3, 0, None), ("26–35", 2, 0, None)])
        for query in ("b_peak", "c_leader", "d_top"):
            self.assertEqual(self.rows(query), [])
        self.db.execute("DELETE FROM Users")
        self.assertEqual(self.rows("a_spending"), [
            ("18–25", 0, None, None), ("26–35", 0, None, None)])

    def test_free_products(self):
        self.db.execute("DELETE FROM Purchases")
        self.db.execute("UPDATE Items SET price=0")
        self.db.execute("INSERT INTO Purchases VALUES (1,1,101,'2025-12-31')")
        self.assertEqual(self.rows("d_top"), [(101, 0, None)])

    def test_invalid_data(self):
        for sql in ("INSERT INTO Users VALUES (8,-1)",
                    "INSERT INTO Users VALUES (8,21.5)",
                    "INSERT INTO Items VALUES (106,-100)",
                    "INSERT INTO Purchases VALUES (12,99,101,'2025-01-01')",
                    "INSERT INTO Purchases VALUES (12,1,999,'2025-01-01')",
                    "INSERT INTO Purchases VALUES (1,1,101,'2025-01-01')"):
            with self.subTest(sql=sql), self.assertRaises(sqlite3.IntegrityError):
                self.db.execute(sql)

    def test_invalid_period(self):
        for year in (0, 9999):
            with self.assertRaises(ValueError):
                periods(year, date(2026, 1, 1))
