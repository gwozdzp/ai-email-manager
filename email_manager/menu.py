from email_manager.contacts import show_contacts
from email_manager.probelauf import days_for, probelauf
from email_manager.run import run


def ask_probelauf() -> None:
    days = days_for(input("Zeitfenster: 1=1 Woche, 2=2 Wochen, 3=2 Tage: ").strip())
    if days is None:
        print("Unbekannte Eingabe.")
    else:
        probelauf(days)


OPTIONS = {
    "1": ("Kontakte anzeigen", show_contacts),
    "2": ("Neue Mails laden, analysieren, freigeben", run),
    "3": ("Probelauf für ein Zeitfenster", ask_probelauf),
    "q": ("Beenden", None),
}


def main() -> None:
    while True:
        print()
        for key, (text, _) in OPTIONS.items():
            print(f"  {key}  {text}")
        choice = input("Auswahl: ").strip().lower()
        if choice not in OPTIONS:
            print("Unbekannte Eingabe.")
            continue
        action = OPTIONS[choice][1]
        if action is None:
            break
        action()


if __name__ == "__main__":
    main()