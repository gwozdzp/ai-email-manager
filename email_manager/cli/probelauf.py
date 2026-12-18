import sys
from datetime import datetime

from email_manager.cli.analyze import analyze
from email_manager.storage import report_for, uids_since
from email_manager.mail.sync import sync

WINDOWS = {"1": 7, "2": 14, "3": 2}   # Taste -> Tage


def days_for(choice: str) -> int | None:
    return WINDOWS.get(choice)


def probelauf(days: int) -> list:
    sync()
    print("\n== analyze ==")
    analyze()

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
    return rows

if __name__ == "__main__":
    choice = (sys.argv[1] if len(sys.argv) > 1
              else input("Zeitfenster: 1=1 Woche, 2=2 Wochen, 3=2 Tage: ")).strip()
    days = days_for(choice)
    if days is None:
        raise SystemExit("Unbekannte Eingabe, Abbruch.")
    probelauf(days)