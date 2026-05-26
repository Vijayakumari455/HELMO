"""
Create a fake SQLite database with users and a government account.
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "fake_fines.db"

schema = '''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate TEXT UNIQUE,
    name TEXT,
    account TEXT,
    balance INTEGER
);

CREATE TABLE IF NOT EXISTS government (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    account TEXT,
    balance INTEGER
);

CREATE TABLE IF NOT EXISTS violations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate TEXT,
    video TEXT,
    frame INTEGER,
    amount INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
'''

sample_users = [
    ("TN05AT7024", "User A", "ACC001", 5000),
    ("KL09403439", "User B", "ACC002", 2000)
]

def create_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(schema)
    conn.commit()

    # Insert government account if not exists
    cur.execute("SELECT COUNT(*) FROM government")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO government (name, account, balance) VALUES (?, ?, ?)",
                    ("Government", "GOV_ACCOUNT", 0))

    # Insert sample users
    for plate, name, acct, bal in sample_users:
        try:
            cur.execute("INSERT INTO users (plate, name, account, balance) VALUES (?, ?, ?, ?)",
                        (plate, name, acct, bal))
        except sqlite3.IntegrityError:
            pass

    conn.commit()
    conn.close()
    print(f"✅ Created DB at: {DB_PATH}")

if __name__ == '__main__':
    create_db()
