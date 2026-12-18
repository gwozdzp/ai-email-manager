import ollama


def show_contacts() -> str:
    """Zeigt die geschützten Kontakte und behaltenen Absender an."""
    return "ok"


def probelauf(days: int) -> str:
    """Prüft die Mails der letzten Tage im Probelauf, ohne etwas zu verschieben.

    Args:
        days: Anzahl der Tage, die geprüft werden sollen.
    """
    return "ok"


SYSTEM = ("Du bist die Steuerung eines E-Mail-Assistenten. Wähle für die "
          "Eingabe des Nutzers das passende Werkzeug. Passt keines, "
          "antworte kurz auf Deutsch, dass du das nicht kannst.")

for text in ["Probelauf für die letzten 2 Tage",
             "zeig mir meine Kontakte",
             "Lösche alle Mails von heute"]:
    response = ollama.chat(
        model="qwen3.5:9b",
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": text}],
        tools=[show_contacts, probelauf],
        think=False,
        options={"temperature": 0},
    )
    calls = response.message.tool_calls or []
    print(text, "->",
          [(c.function.name, dict(c.function.arguments)) for c in calls]
          or response.message.content)