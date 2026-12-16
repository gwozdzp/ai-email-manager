from email_manager.mail_client import fetch_new, server_uids, uid_validity
from email_manager.storage import (check_uidvalidity, known_uids,
                                   remove_missing, save_mails)


def sync() -> None:
    check_uidvalidity(uid_validity())
    print("== Import ==")
    for batch in fetch_new(known_uids()):
        print("Gespeichert:", save_mails(batch))
    print("Lokal entfernt:", remove_missing(server_uids()))