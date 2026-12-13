import logging

from email_manager.mail_client import _connect, _parse

TRASH = "INBOX.Trash"
logging.basicConfig(filename="data/actions.log", level=logging.INFO,
                    format="%(asctime)s %(message)s")


def move_to_trash(expected: dict) -> list:
    """expected: uid -> (Absender, Betreff) laut Freigabe"""
    moved, uids = [], list(expected)
    with _connect() as client:
        client.select_folder("INBOX")
        for i in range(0, len(uids), 100):
            data = client.fetch(uids[i:i + 100], ["BODY.PEEK[HEADER]"])
            safe = []
            for uid, raw in data.items():
                m = _parse(uid, raw[b"BODY[HEADER]"])
                if (m.sender, m.subject) == expected.get(uid):
                    safe.append(uid)
            if safe:
                logging.info("Verschiebe UIDs %s", safe)
                client.move(safe, TRASH)
                moved += safe
                logging.info("Erledigt: %d", len(safe))
    return moved