# Daily export pipeline (demo)

A small Python project that exports one day of transactions from a database to a CSV file, and is designed to run automatically every day.

It uses **fake data** that imitates an online casino database (customers and transactions with timestamps). No real data is included.

## The problem
A business user needs a daily CSV with all transactions for one calendar day. The scenario: the database is in Denmark and the analyst works in Greece, so "which day" must be defined in Danish local time.

## How it works
- `make_fake_data.py` creates a SQLite database (`casino.db`) with about 5,700 fake transactions over 14 days.
- `export_daily.py` exports one day to `exports/export_YYYY-MM-DD.csv`.
  - By default it exports **yesterday in Danish time**.
  - `--day YYYY-MM-DD` exports a specific day.
  - `--lookback N` re-writes the last N days, to catch transactions that arrive late. Files have fixed names, so they are simply overwritten with the corrected data.
  - Every run is written to `export.log`; a failure is logged with its error.

## Design choices
- **Half-open time interval** (`ts >= start AND ts < next day`) so no second is lost or counted twice.
- **Parameters, not string concatenation**, in the SQL query.
- The day is calculated with `zoneinfo`, so daylight saving time is handled in Python and not by hand.
- - **Semicolon separator and decimal comma** in the CSV, so it opens correctly in Excel with Greek regional settings.

## Run it
```
pip install pandas
python make_fake_data.py
python export_daily.py --lookback 3
```
The fake data always covers the 14 days before you run `make_fake_data.py`, so the default export (yesterday) always has data. Run it again to refresh the dates.

## Run it every day
- Windows: Task Scheduler, for example every day at 02:00, running `python export_daily.py`.
- Linux: cron, for example `0 2 * * * cd /path/to/project && python export_daily.py --lookback 3`.

## Things I would check in a real system
- Which time zone the database stores (UTC or local time). Local time has a repeated hour when clocks go back in autumn.
- Personal data (GDPR): hide or pseudonymise `customer_id` before sharing a file.
- Credentials in environment variables, not in the code.
- An alert (email) when a run fails.

## Next steps
- Switch the connection to SQL Server or PostgreSQL with SQLAlchemy.
- Add a simple Power BI report that reads the CSV files.
