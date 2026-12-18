import ollama

from email_manager.classifier import MODEL
from email_manager.contacts import show_contacts as _show_contacts
from email_manager.probelauf import probelauf as _probelauf

SYSTEM = ("Du bist die Steuerung eines E-Mail-Assistenten. Wähle für die "
          "Eingabe des Nutzers das passende Werkzeug. Passt keines, "
          "antworte kurz auf Deutsch, dass du das nicht kannst.")


def show_contacts() -> str:
    """Zeigt die geschützten Kontakte und behaltenen Absender an."""
    _show_contacts()
    return "Kontakte angezeigt."


def probelauf(days: int) -> str:
    """Prüft die Mails der letzten Tage im Probelauf, ohne etwas zu verschieben.

    Args:
        days: Anzahl der Tage, die geprüft werden sollen.
    """
    days = int(days)
    if not 1 <= days <= 31:
        return "Der Zeitraum muss zwischen 1 und 31 Tagen liegen."
    _probelauf(days)
    return "Probelauf fertig."


TOOLS = {"show_contacts": show_contacts, "probelauf": probelauf}


def handle(text: str) -> None:
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": text}],
        tools=list(TOOLS.values()),
        think=False,
        options={"temperature": 0},
    )
    calls = response.message.tool_calls or []
    if not calls:
        print(response.message.content)
        return
    for call in calls:
        tool = TOOLS.get(call.function.name)
        if tool is None:
            print("Unbekanntes Werkzeug:", call.function.name)
            continue
        try:
            result = tool(**call.function.arguments)
        except (TypeError, ValueError):
            print("Ungültige Angaben, nichts ausgeführt.")
            continue
        print(result)


def chat() -> None:
    print("Schreib, was ich tun soll (leer = zurück).")
    while True:
        text = input("> ").strip()
        if not text:
            break
        handle(text)