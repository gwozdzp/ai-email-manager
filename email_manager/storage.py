import sqlite3
from email.utils import parseaddr
from pathlib import Path
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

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

ANALYSIS_SCHEMA = """
CREATE TABLE IF NOT EXISTS analysis (
    uid INTEGER PRIMARY KEY, category TEXT,
    reason TEXT, decision TEXT
)
"""


def open_mails() -> list[tuple]:
    con = sqlite3.connect(DB_PATH)
    con.execute(ANALYSIS_SCHEMA)
    rows = con.execute("""
        SELECT m.uid, m.sender, m.address, m.subject
        FROM mails m LEFT JOIN analysis a ON a.uid = m.uid
        WHERE a.uid IS NULL ORDER BY m.uid""").fetchall()
    con.close()
    return rows


def save_analysis(uid, category, reason, decision) -> None:
    con = sqlite3.connect(DB_PATH)
    with con:
        con.execute("INSERT OR REPLACE INTO analysis VALUES (?, ?, ?, ?)",
                    (uid, category, reason, decision))
    con.close()

APPROVAL_SCHEMA = """
CREATE TABLE IF NOT EXISTS approvals (
    uid INTEGER PRIMARY KEY,
    approved_at TEXT DEFAULT CURRENT_TIMESTAMP
)
"""


def open_proposals() -> list[tuple]:
    con = sqlite3.connect(DB_PATH)
    con.execute(APPROVAL_SCHEMA)
    rows = con.execute("""
        SELECT m.address, m.uid, a.category, m.subject
        FROM analysis a
        JOIN mails m ON m.uid = a.uid
        LEFT JOIN approvals p ON p.uid = a.uid
        WHERE a.decision = 'vorschlagen' AND p.uid IS NULL""").fetchall()
    con.close()
    return rows


def approve(uids: list[int]) -> None:
    con = sqlite3.connect(DB_PATH)
    with con:
        con.executemany("INSERT OR IGNORE INTO approvals (uid) VALUES (?)",
                        [(uid,) for uid in uids])
    con.close()

MOVED_SCHEMA = """CREATE TABLE IF NOT EXISTS moved (
    uid INTEGER PRIMARY KEY, moved_at TEXT DEFAULT CURRENT_TIMESTAMP)"""


def approved_open(limit: int) -> dict:
    con = sqlite3.connect(DB_PATH)
    con.execute(MOVED_SCHEMA)
    rows = con.execute("""
        SELECT m.uid, m.sender, m.subject FROM approvals p
        JOIN mails m ON m.uid = p.uid
        LEFT JOIN moved v ON v.uid = p.uid
        WHERE v.uid IS NULL ORDER BY m.uid LIMIT ?""", (limit,)).fetchall()
    con.close()
    return {uid: (sender, subject) for uid, sender, subject in rows}


def mark_moved(uids: list) -> None:
    con = sqlite3.connect(DB_PATH)
    with con:
        con.executemany("INSERT OR IGNORE INTO moved (uid) VALUES (?)",
                        [(u,) for u in uids])
    con.close()


def check_uidvalidity(current: int) -> None:
    con = sqlite3.connect(DB_PATH)
    with con:
        con.execute("CREATE TABLE IF NOT EXISTS meta "
                    "(key TEXT PRIMARY KEY, value INTEGER)")
        con.execute("INSERT OR IGNORE INTO meta VALUES ('uidvalidity', ?)",
                    (current,))
    stored = con.execute("SELECT value FROM meta "
                         "WHERE key = 'uidvalidity'").fetchone()[0]
    con.close()
    if stored != current:
        raise RuntimeError("UIDVALIDITY geändert, Datenbank neu aufbauen.")

def remove_missing(present: set[int]) -> int:
    if not present:
        return 0
    gone = [(uid,) for uid in known_uids() - present]
    con = sqlite3.connect(DB_PATH)
    with con:
        con.executemany("DELETE FROM mails WHERE uid = ?", gone)
    con.close()
    return len(gone)

def uids_since(days: int) -> set[int]:
    limit = datetime.now(timezone.utc) - timedelta(days=days)
    with sqlite3.connect(DB_PATH) as db:
        rows = db.execute("SELECT uid, date FROM mails").fetchall()
    found = set()
    for uid, date in rows:
        try:
            if parsedate_to_datetime(date) >= limit:
                found.add(uid)
        except (TypeError, ValueError):
            pass   # Datum nicht lesbar: Mail wird nicht angefasst
    return found

def report_for(uids: set[int]):
    with sqlite3.connect(DB_PATH) as db:
        rows = db.execute(
            "SELECT m.uid, m.address, m.subject, a.category, a.decision "
            "FROM mails m LEFT JOIN analysis a ON a.uid = m.uid "
            "ORDER BY m.uid").fetchall()
    return [row for row in rows if row[0] in uids]