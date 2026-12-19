import sqlite3
from email.utils import parseaddr, parsedate_to_datetime
from pathlib import Path
from datetime import datetime, timedelta, timezone
from collections import Counter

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
ANALYSIS_SCHEMA = """
CREATE TABLE IF NOT EXISTS analysis (
    uid INTEGER PRIMARY KEY, category TEXT,
    reason TEXT, decision TEXT
)
"""
APPROVAL_SCHEMA = """
CREATE TABLE IF NOT EXISTS approvals (
    uid INTEGER PRIMARY KEY,
    approved_at TEXT DEFAULT CURRENT_TIMESTAMP
)
"""
MOVED_SCHEMA = """CREATE TABLE IF NOT EXISTS moved (
    uid INTEGER PRIMARY KEY, moved_at TEXT DEFAULT CURRENT_TIMESTAMP)"""

META_SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value INTEGER)
"""
KEPT_SCHEMA = """
CREATE TABLE IF NOT EXISTS kept_senders (
    address TEXT PRIMARY KEY,
    kept_at TEXT DEFAULT CURRENT_TIMESTAMP
)
"""
GOLD_SCHEMA = """
CREATE TABLE IF NOT EXISTS gold (
    uid INTEGER PRIMARY KEY, sender TEXT, address TEXT,
    subject TEXT, should_delete INTEGER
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

def open_proposals() -> list[tuple]:
    con = sqlite3.connect(DB_PATH)
    con.execute(APPROVAL_SCHEMA)
    con.execute(KEPT_SCHEMA)
    rows = con.execute("""
        SELECT m.address, m.uid, a.category, m.subject
        FROM analysis a
        JOIN mails m ON m.uid = a.uid
        LEFT JOIN approvals p ON p.uid = a.uid
        WHERE a.decision = 'vorschlagen' AND p.uid IS NULL
          AND m.address NOT IN (SELECT address FROM kept_senders)
        """).fetchall()
    con.close()
    return rows

def approve(uids: list[int]) -> None:
    con = sqlite3.connect(DB_PATH)
    with con:
        con.executemany("INSERT OR IGNORE INTO approvals (uid) VALUES (?)",
                        [(uid,) for uid in uids])
    con.close()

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
        con.execute(META_SCHEMA)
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

def keep_sender(address: str) -> None:
    con = sqlite3.connect(DB_PATH)
    with con:
        con.execute(KEPT_SCHEMA)
        con.execute("INSERT OR IGNORE INTO kept_senders (address) VALUES (?)",
                    (address,))
    con.close()

def kept_senders() -> set[str]:
    con = sqlite3.connect(DB_PATH)
    con.execute(KEPT_SCHEMA)
    rows = con.execute("SELECT address FROM kept_senders").fetchall()
    con.close()
    return {row[0] for row in rows}

def unlabeled_sample(n: int, categories: tuple = ()) -> list[tuple]:
    sql = """
        SELECT m.uid, m.sender, m.address, m.subject
        FROM mails m
        JOIN analysis a ON a.uid = m.uid
        LEFT JOIN gold g ON g.uid = m.uid
        WHERE g.uid IS NULL"""
    params: list = []
    if categories:
        sql += " AND a.category IN (%s)" % ",".join("?" * len(categories))
        params += list(categories)
    sql += " ORDER BY RANDOM() LIMIT ?"
    params.append(n)
    con = sqlite3.connect(DB_PATH)
    con.execute(GOLD_SCHEMA)
    rows = con.execute(sql, params).fetchall()
    con.close()
    return rows

def save_label(uid, sender, address, subject, should_delete: bool) -> None:
    con = sqlite3.connect(DB_PATH)
    with con:
        con.execute(GOLD_SCHEMA)
        con.execute("INSERT OR REPLACE INTO gold VALUES (?, ?, ?, ?, ?)",
                    (uid, sender, address, subject, int(should_delete)))
    con.close()

def gold_rows() -> list[tuple]:
    con = sqlite3.connect(DB_PATH)
    con.execute(GOLD_SCHEMA)
    rows = con.execute("SELECT sender, address, subject, should_delete "
                       "FROM gold").fetchall()
    con.close()
    return rows

def top_senders(days: int, limit: int = 5) -> list[tuple]:
    uids = uids_since(days)
    with sqlite3.connect(DB_PATH) as db:
        rows = db.execute("SELECT uid, address FROM mails").fetchall()
    counts = Counter(address for uid, address in rows if uid in uids)
    return counts.most_common(limit)

def search_mails(address_part: str = "", subject_part: str = "",
                 days: int = 0, limit: int = 50) -> tuple[list, int]:
    with sqlite3.connect(DB_PATH) as db:
        rows = db.execute("SELECT uid, date, address, subject "
                          "FROM mails ORDER BY uid DESC").fetchall()
    recent = uids_since(days) if days else None
    a, s = address_part.casefold(), subject_part.casefold()
    found = [r for r in rows
             if a in r[2].casefold() and s in (r[3] or "").casefold()
             and (recent is None or r[0] in recent)]
    return found[:limit], len(found)