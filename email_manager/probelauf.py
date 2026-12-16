import runpy 
import sys  

from datetime import datetime
from email_manager.mail_client import fetch_new, server_uids, uid_validity
from email_manager.storage import (check_uidvalidity, known_uids,
                                   remove_missing, report_for,
                                   save_mails, uids_since)

WINDOWS = {"1": 7, "2": 14, "3": 2}   # Taste -> Tage

choice = (sys.argv[1] if len(sys.argv) > 1
          else input("Zeitfenster: 1=1 Woche, 2=2 Wochen, 3=2 Tage: ")).strip()
if choice not in WINDOWS:
    raise SystemExit("Unbekannte Eingabe, Abbruch.")
days = WINDOWS[choice]

check_uidvalidity(uid_validity())
print("== Import ==")
for batch in fetch_new(known_uids()):
    print("Gespeichert:", save_mails(batch))
print("Lokal entfernt:", remove_missing(server_uids()))

print("\n== analyze ==")
runpy.run_module("email_manager.analyze", run_name="__main__")

print(f"\n== Probelauf: letzte {days} Tage ==")
rows = report_for(uids_since(days))
for uid, address, subject, category, decision in rows:
    print(f"{decision or '-':11} {category or '-':16} "
          f"{address[:28]} | {subject[:40]}")
count = sum(1 for row in rows if row[4] == "vorschlagen")
print(f"\n{len(rows)} Mails im Fenster, {count} würden in den Papierkorb.")
print("Probelauf: Es wurde nichts verschoben.")

with open("data/probelauf.log", "a", encoding="utf-8") as log:
    log.write(f"{datetime.now():%Y-%m-%d %H:%M} | {days} Tage | "
              f"{len(rows)} Mails | {count} vorschlagen\n")
    for row in rows:
        if row[4] == "vorschlagen":
            log.write(f"   würde verschieben: {row[1]} | {row[2][:60]}\n")