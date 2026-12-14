import runpy

from email_manager.mail_client import fetch_new, server_uids,uid_validity
from email_manager.storage import (check_uidvalidity, known_uids, remove_missing ,save_mails)

check_uidvalidity(uid_validity())

print("== Import ==")
for batch in fetch_new(known_uids()):
    print("Gespeichert:", save_mails(batch))
print("Lokal entfernt:", remove_missing(server_uids()))

for step in ("analyze", "review", "apply"):
    print(f"\n== {step} ==")
    runpy.run_module(f"email_manager.{step}", run_name="__main__")

print("\nFertig.")