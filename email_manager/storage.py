import sqlite3
from email.utils import parseaddr
from pathlib import Path

DB_PATH = Path("data/mails.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS mails (
    uid     INTEGER PRIMARY KEY,
    date    TEXT,
    sender  TEXT,
    address TEXT,
    subject TEXT
)
"""


def save_mails(mails) -> int:
    rows = [(m.uid, m.date, m.sender,
             parseaddr(m.sender)[1].lower(), m.subject)
            for m in mails]
    con = sqlite3.connect(DB_PATH)
    with con:
        con.execute(SCHEMA)
        con.executemany(
            "INSERT OR IGNORE INTO mails VALUES (?, ?, ?, ?, ?)", rows)
    total = con.execute("SELECT COUNT(*) FROM mails").fetchone()[0]
    con.close()
    return total

def known_uids() -> set[int]:
    con = sqlite3.connect(DB_PATH)
    con.execute(SCHEMA)
    uids = {row[0] for row in con.execute("SELECT uid FROM mails")}
    con.close()
    return uids

def load_mails() -> list[tuple[str, str]]:
    con = sqlite3.connect(DB_PATH)
    rows = con.execute("SELECT address, subject FROM mails").fetchall()
    con.close()
    return rows