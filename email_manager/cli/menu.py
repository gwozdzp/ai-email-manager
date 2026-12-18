from email_manager.cli.contacts import show_contacts
from email_manager.cli.probelauf import days_for, probelauf
from email_manager.cli.run import run
from email_manager.ai.assistant import chat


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
    "4": ("Auftrag per Text eingeben", chat),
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