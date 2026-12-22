"""Creates a small SQLite database with FAKE casino-style transactions.
Timestamps are stored in Danish local time (Europe/Copenhagen), as text."""
import random, sqlite3
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

random.seed(42)
con = sqlite3.connect("casino.db")
con.executescript("""
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    country     TEXT
);
CREATE TABLE transactions (
    transaction_id INTEGER PRIMARY KEY,
    customer_id    INTEGER NOT NULL REFERENCES customers(customer_id),
    game_type      TEXT,
    amount         REAL,
    ts             TEXT NOT NULL      -- 'YYYY-MM-DD HH:MM:SS', Danish local time
);
CREATE INDEX idx_transactions_ts ON transactions(ts);
""")
con.executemany("INSERT INTO customers VALUES (?, ?)",
                [(i, random.choice(["DK", "DK", "DK", "SE", "NO"])) for i in range(1, 201)])
end = datetime.now(ZoneInfo("Europe/Copenhagen")).replace(tzinfo=None, microsecond=0)
start = end - timedelta(days=14)
rows, t, tid = [], start, 1
while t < end:
    t += timedelta(seconds=random.randint(20, 400))
    rows.append((tid, random.randint(1, 200),
                 random.choice(["slots", "roulette", "blackjack", "poker"]),
                 round(random.uniform(1, 500), 2), t.strftime("%Y-%m-%d %H:%M:%S")))
    tid += 1
con.executemany("INSERT INTO transactions VALUES (?, ?, ?, ?, ?)", rows)
con.commit()
print(f"Inserted {len(rows)} fake transactions.")
