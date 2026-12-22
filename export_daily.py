"""Exports one day of transactions (Danish local time) to a CSV file.

Usage:
    python export_daily.py                  # yesterday in Denmark
    python export_daily.py --day 2026-12-21 # a specific day
    python export_daily.py --lookback 3     # yesterday and the 2 days before it
                                            # (re-written, to catch late-arriving data)
"""
import argparse, logging, sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd

DB_PATH = "casino.db"
OUT_DIR = Path("exports")
LOCAL_TZ = ZoneInfo("Europe/Copenhagen")

logging.basicConfig(filename="export.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")


def export_day(con, day):
    start = datetime.combine(day, datetime.min.time())
    end = start + timedelta(days=1)          # half-open: end is NOT included
    df = pd.read_sql_query(
        "SELECT transaction_id, customer_id, game_type, amount, ts "
        "FROM transactions WHERE ts >= ? AND ts < ? ORDER BY ts",
        con, params=(start.strftime("%Y-%m-%d %H:%M:%S"), end.strftime("%Y-%m-%d %H:%M:%S")))
    out = OUT_DIR / f"export_{day:%Y-%m-%d}.csv"
    df.to_csv(out, index=False, sep=";", decimal=",")            # same name -> overwritten each run
    return out, len(df)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--day", help="YYYY-MM-DD (Danish local date)")
    p.add_argument("--lookback", type=int, default=1, help="how many days to (re)write")
    a = p.parse_args()

    if a.day:
        last_day = datetime.strptime(a.day, "%Y-%m-%d").date()
    else:
        last_day = datetime.now(LOCAL_TZ).date() - timedelta(days=1)

    OUT_DIR.mkdir(exist_ok=True)
    try:
        with sqlite3.connect(DB_PATH) as con:
            for i in range(a.lookback):
                out, n = export_day(con, last_day - timedelta(days=i))
                logging.info("OK %s rows=%d", out.name, n)
                print(f"{out}  ({n} rows)")
    except Exception:
        logging.exception("Export FAILED")
        raise


if __name__ == "__main__":
    main()
