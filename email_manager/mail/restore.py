import logging
from datetime import date, timedelta

from email_manager.mail.client import _connect, _parse
from email_manager.mail.trash import TRASH


def find_in_trash(address_part: str = "", subject_part: str = "",
                  days: int = 0, limit: int = 200) -> tuple[list, int]:
    criteria = []
    if address_part:
        criteria += ["FROM", address_part]
    if days:
        criteria += ["SINCE", date.today() - timedelta(days=days)]
    if not criteria:
        criteria = ["ALL"]
    found = []
    with _connect() as client:
        client.select_folder(TRASH, readonly=True)
        uids = client.search(criteria)
        for i in range(0, len(uids), 200):
            data = client.fetch(uids[i:i + 200], ["BODY.PEEK[HEADER]"])
            for uid, raw in data.items():
                m = _parse(uid, raw[b"BODY[HEADER]"])
                if subject_part.casefold() in m.subject.casefold():
                    found.append((uid, m.sender, m.subject, m.date))
    found.sort(reverse=True)
    return found[:limit], len(found)


def restore_from_trash(expected: dict) -> list:
    """expected: uid -> (Absender, Betreff) der Mails im Papierkorb"""
    restored, uids = [], list(expected)
    with _connect() as client:
        client.select_folder(TRASH)
        for i in range(0, len(uids), 100):
            data = client.fetch(uids[i:i + 100], ["BODY.PEEK[HEADER]"])
            safe = []
            for uid, raw in data.items():
                m = _parse(uid, raw[b"BODY[HEADER]"])
                if (m.sender, m.subject) == expected.get(uid):
                    safe.append(uid)
            if safe:
                logging.info("Hole zurück UIDs %s", safe)
                client.move(safe, "INBOX")
                restored += safe
                logging.info("Zurückgeholt: %d", len(safe))
    return restored