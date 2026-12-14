"""Выполнить четыре SQL-запроса на демонстрационных покупках."""
import argparse
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

SQL = Path(__file__).resolve().parent / "sql"
QUERIES = {
    "a_spending": "А. Средние траты",
    "b_peak": "Б. Пиковый месяц у пользователей 35+",
    "c_leader": "В. Лидер за последние 12 месяцев",
    "d_top": "Г. Топ-3 по выручке",
}


def read_sql(name):
    return (SQL / (name + ".sql")).read_text(encoding="utf-8")


def database(demo=False):
    db = sqlite3.connect(":memory:")
    db.executescript(read_sql("schema"))
    if demo:
        db.executescript(read_sql("demo"))
    return db


def periods(year, as_of):
    if not 1 <= year <= 9998 or not 2 <= as_of.year <= 9998:
        raise ValueError("Год отчёта 1–9998, год даты среза 2–9998")
    # Например, на 31 марта включаем 1 апреля прошлого года и 31 марта.
    try:
        previous = as_of.replace(year=as_of.year - 1)
    except ValueError:  # 29 февраля
        previous = as_of.replace(year=as_of.year - 1, day=28)
    day = timedelta(days=1)
    return dict(start=date(year, 1, 1).isoformat(), end=date(year + 1, 1, 1).isoformat(),
                since=(previous + day).isoformat(), until=(as_of + day).isoformat())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2025, help="Год для А, Б и Г")
    parser.add_argument("--as-of", default="2026-03-31", help="Последний день для В")
    args = parser.parse_args()
    try:
        params = periods(args.year, date.fromisoformat(args.as_of))
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Год {args.year}  |  Скользящий период {params['since']} — {args.as_of}")
    with closing(database(demo=True)) as db:
        for query, title in QUERIES.items():
            cur = db.execute(read_sql(query), params)
            print("\n" + title)
            print(" | ".join(col[0] for col in cur.description))
            rows = cur.fetchall()
            if not rows:
                print("Нет покупок")
            for row in rows:
                print(" | ".join("—" if v is None else
                                 f"{v:.2f}" if isinstance(v, float) else str(v)
                                 for v in row))


if __name__ == "__main__":
    main()
