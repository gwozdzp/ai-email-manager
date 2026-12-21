import ollama

from email.utils import parseaddr
from collections import Counter

from email_manager.cli.contacts import show_contacts as _show_contacts
from email_manager.cli.probelauf import probelauf as _probelauf
from email_manager.storage import approve, approved_open, kept_senders, mark_moved, top_senders, search_mails, keep_sender, report_for, uids_since
from email_manager.mail.body import fetch_text, fetch_pdf_text
from email_manager.mail.protocol import summary
from email_manager.mail.restore import find_in_trash, restore_from_trash
from email_manager.mail.trash import move_to_trash
from email_manager.ai.classifier import MODEL
from email_manager.ai.extractor import extract_events, extract_invoice
from email_manager.logic.ics import write_ics
from email_manager.logic.rules import has_injection_text


SYSTEM = ("Du bist die Steuerung eines E-Mail-Assistenten. Wähle für die "
          "Eingabe des Nutzers das passende Werkzeug. 'Diese Woche' heißt "
          "7 Tage. Verschieben nur, wenn der Nutzer es ausdrücklich verlangt. "
          "Wähle nur ein Werkzeug, das genau zur Aufgabe passt. Ein Probelauf "
          "ist keine Statistik. Mails schreiben, beantworten, weiterleiten "
          "oder endgültig löschen kannst du nicht. Dafür rufst du kein "
          "Werkzeug auf, sondern antwortest kurz auf Deutsch, dass du das "
          "nicht kannst.")

STATE = {"rows": []} 

def show_contacts() -> str:
    """Zeigt die geschützten Kontakte und behaltenen Absender an."""
    _show_contacts()
    return "Kontakte angezeigt."


def probelauf(days: int) -> str:
    """Analysiert und bewertet die Mails der letzten Tage im Probelauf.

    Jede Mail bekommt eine Kategorie und eine Entscheidung (behalten, prüfen
    oder vorschlagen). Verschiebt nichts. Für Aufträge wie "analysiere die
    Mails", "prüfe die Mails" oder "was würde aufgeräumt werden".

    Args:
        days: Anzahl der Tage, die geprüft werden sollen.
    """
    days = int(days)
    if not 1 <= days <= 31:
        return "Der Zeitraum muss zwischen 1 und 31 Tagen liegen."
    STATE["rows"] = _probelauf(days)
    return f"Analyse fertig, {len(STATE['rows'])} Mails."

def verschiebe_vorschlaege(senders: str = "") -> str:
    """Legt die zuletzt vorgeschlagenen Mails in den Papierkorb, nach Rückfrage.
    Nur aufrufen, wenn der Nutzer ausdrücklich verschieben oder löschen will.

    Args:
        senders: Teile von Absenderadressen, durch Komma getrennt. Leer heißt alle Vorschläge.
    """
    if not STATE["rows"]:
        return "Erst die Mails analysieren."
    kept = kept_senders()
    proposals = [r for r in STATE["rows"]
                 if r[4] == "vorschlagen" and r[1] not in kept]
    wanted = [s.strip().lower() for s in senders.split(",") if s.strip()]
    if wanted:
        proposals = [r for r in proposals if any(w in r[1] for w in wanted)]
    if not proposals:
        return "Keine passenden Vorschläge."

    for row in proposals:
        print(f"{row[1][:35]:35} | {row[2][:40]}")
    if input(f"{len(proposals)} in den Papierkorb? Tippe JA: ") != "JA":
        return "Abgebrochen, nichts verschoben."

    uids = {row[0] for row in proposals}
    approve(list(uids))
    expected = {u: v for u, v in approved_open(5000).items() if u in uids}
    moved = move_to_trash(expected)
    mark_moved(moved)
    return f"Verschoben: {len(moved)}"

def haeufigste_absender(days: int) -> str:
    """Zeigt die Absender, von denen in den letzten Tagen die meisten Mails kamen. Verändert nichts.

    Args:
        days: Anzahl der Tage.
    """
    days = int(days)
    if not 1 <= days <= 365:
        return "Der Zeitraum muss zwischen 1 und 365 Tagen liegen."
    for address, count in top_senders(days):
        print(f"{count:4}  {address}")
    return "Fertig."

def suche_mails(absender: str = "", betreff: str = "", days: int = 0) -> str:
    """Sucht Mails nach Teil der Absenderadresse, Wort im Betreff und oder Zeitraum. Verändert nichts.

    Args:
        absender: Teil der Absenderadresse, zum Beispiel flaconi. Leer heißt egal.
        betreff: Wort im Betreff. Leer heißt egal.
        days: Nur Mails der letzten Tage. 0 heißt kein Zeitraum.
    """
    days = int(days)
    if not (absender or betreff or days):
        return "Bitte Absender, Betreff oder Zeitraum angeben."
    rows, total = search_mails(absender, betreff, days)
    for uid, date, address, subject in rows:
        print(f"{date[5:16]}  {address[:30]:30} | {(subject or '')[:50]}")
    more = f", die ersten {len(rows)} gezeigt" if total > len(rows) else ""
    return f"{total} Treffer{more}."

def suche_papierkorb(absender: str = "", betreff: str = "", days: int = 0) -> str:
    """Sucht im Papierkorb nach Mails. Verändert nichts.

    Args:
        absender: Teil der Absenderadresse. Leer heißt egal.
        betreff: Wort im Betreff. Leer heißt egal.
        days: Nur Mails der letzten Tage. 0 heißt kein Zeitraum.
    """
    rows, total = find_in_trash(absender, betreff, int(days))
    for uid, sender, subject, date in rows:
        print(f"{date[5:16]}  {parseaddr(sender)[1][:30]:30} | {subject[:50]}")
    return f"{total} Treffer im Papierkorb."


def hole_zurueck(absender: str = "", betreff: str = "", days: int = 0) -> str:
    """Holt Mails aus dem Papierkorb zurück in den Posteingang, nach Rückfrage.
    Nur aufrufen, wenn der Nutzer ausdrücklich zurückholen oder wiederherstellen will.

    Args:
        absender: Teil der Absenderadresse. Leer heißt egal.
        betreff: Wort im Betreff. Leer heißt egal.
        days: Nur Mails der letzten Tage. 0 heißt kein Zeitraum.
    """
    days = int(days)
    if not (absender or betreff or days):
        return "Bitte Absender, Betreff oder Zeitraum angeben."
    rows, total = find_in_trash(absender, betreff, days)
    if not rows:
        return "Keine passenden Mails im Papierkorb."
    for uid, sender, subject, date in rows:
        print(f"{date[5:16]}  {parseaddr(sender)[1][:30]:30} | {subject[:50]}")
    if total > len(rows):
        print(f"(nur die ersten {len(rows)} von {total})")
    if input(f"{len(rows)} zurück in den Posteingang? Tippe JA: ") != "JA":
        return "Abgebrochen, nichts zurückgeholt."
    expected = {uid: (sender, subject) for uid, sender, subject, _ in rows}
    restored = restore_from_trash(expected)
    if restored and input("Diese Absender künftig immer behalten? (j/n): "
                          ).strip().lower() == "j":
        for uid in restored:
            keep_sender(parseaddr(expected[uid][0])[1].lower())
    return f"Zurückgeholt: {len(restored)}"

def protokoll(days: int = 7) -> str:
    """Zeigt, wie viele Mails in den letzten Tagen in den Papierkorb verschoben
    oder zurückgeholt wurden. Verändert nichts. Nennt keine einzelnen Mails.

    Args:
        days: Anzahl Tage, 1 bis 365.
    """
    days = int(days)
    if not 1 <= days <= 365:
        return "Bitte 1 bis 365 Tage angeben."
    data = summary(days)
    if not data:
        return "Keine Aktionen in diesem Zeitraum."
    for day, (moved, restored) in data.items():
        print(f"{day}: {moved} verschoben, {restored} zurückgeholt")
    return f"{sum(m for m, _ in data.values())} verschoben, " \
           f"{sum(r for _, r in data.values())} zurückgeholt."

def statistik(days: int = 7) -> str:
    """Zählt die Mails der letzten Tage pro Kategorie. Verändert nichts.

    Args:
        days: Anzahl Tage, 1 bis 365.
    """
    days = int(days)
    if not 1 <= days <= 365:
        return "Bitte 1 bis 365 Tage angeben."
    rows = report_for(uids_since(days))
    if not rows:
        return "Keine Mails in diesem Zeitraum."
    for category, n in Counter(r[3] for r in rows).most_common():
        print(f"{category:15} {n}")
    return f"{len(rows)} Mails in {days} Tagen (nur Mails, die noch im Posteingang liegen)."

def rechnungen(days: int = 30) -> str:
    """Liest Rechnungsdaten (Betrag, Fälligkeit, Rechnungsnummer) aus dem Text
    und den PDF-Anhängen von Rechnungs-Mails.

    Für Fragen wie "was muss ich bezahlen", "wie hoch war die Rechnung" oder
    "wann ist sie fällig". Nicht zum Suchen von Mails nach Betreff oder
    Absender und nicht zum Weiterleiten oder Beantworten von Mails.

    Args:
        days: Anzahl der Tage, 1 bis 365.
    """
    days = int(days)
    if not 1 <= days <= 365:
        return "Bitte 1 bis 365 Tage angeben."
    rows = [r for r in report_for(uids_since(days)) if r[3] == "rechnung"]
    if not rows:
        return "Keine Rechnungs-Mails in diesem Zeitraum."
    gefunden = 0
    print("Angaben aus den Mails, vor einer Zahlung im Original prüfen.")
    for uid, address, subject, _, _ in rows:
        text = fetch_text(uid)
        if has_injection_text(text):
            print(f"{address[:28]:28} | verdächtig (Befehl im Text), übersprungen")
            continue
        quelle = "Text"
        r = extract_invoice(text)
        if not r.ist_rechnung:
            pdf = fetch_pdf_text(uid)
            if pdf and not has_injection_text(pdf):
                r = extract_invoice(pdf)
                quelle = "PDF"
        if r.ist_rechnung:
            gefunden += 1
            print(f"{address[:28]:28} | {r.betrag} {r.waehrung or ''} | "
                  f"fällig {r.faellig_am or '-'} | {r.rechnungsnummer or '-'} | {quelle}")
        else:
            print(f"{address[:28]:28} | keine Rechnungsdaten gefunden")
    return f"{len(rows)} Rechnungs-Mails geprüft, {gefunden} mit Rechnungsdaten."

def termine(days: int = 14) -> str:
    """Sucht in den Mails der letzten Tage nach künftigen Terminen, zeigt sie
    an und speichert sie als Kalenderdatei (.ics). Verändert keine Mails.

    Args:
        days: Anzahl Tage, 1 bis 90.
    """
    days = int(days)
    if not 1 <= days <= 90:
        return "Bitte 1 bis 90 Tage angeben."
    rows = [r for r in report_for(uids_since(days))
            if r[3] not in ("werbung", "spam")][:50]
    if not rows:
        return "Keine passenden Mails in diesem Zeitraum."
    gesehen, treffer, verdaechtig = set(), [], []
    for i, (uid, address, subject, _, _) in enumerate(rows, 1):
        print(f"Prüfe Mail {i} von {len(rows)} ...", end="\r", flush=True)
        text = fetch_text(uid)
        if has_injection_text(text):
            verdaechtig.append(address)
            continue
        for t in extract_events(text):
            schluessel = (t.beginn, t.titel.casefold())
            if schluessel not in gesehen:
                gesehen.add(schluessel)
                treffer.append((t, address))
    print(" " * 40, end="\r")
    for address in verdaechtig:
        print(f"{address[:28]:28} | verdächtig (Befehl im Text), übersprungen")
    hinweis = f", {len(verdaechtig)} verdächtig übersprungen" if verdaechtig else ""
    treffer.sort(key=lambda x: x[0].beginn)
    if not treffer:
        return f"{len(rows)} Mails geprüft, keine künftigen Termine gefunden{hinweis}."
    print("Angaben aus den Mails, bitte vor dem Eintragen prüfen.")
    for t, address in treffer:
        print(f"{t.beginn.replace('T', ' ')} | {t.titel} | {t.ort or '-'} | {address[:25]}")
    pfad = write_ics([t for t, _ in treffer])
    return f"{len(rows)} Mails geprüft, {len(treffer)} Termine{hinweis}. Kalenderdatei: {pfad}"

TOOLS = {"show_contacts": show_contacts, 
         "probelauf": probelauf,
         "verschiebe_vorschlaege": verschiebe_vorschlaege,
         "haeufigste_absender": haeufigste_absender, 
         "suche_mails": suche_mails,
         "suche_papierkorb": suche_papierkorb,
         "hole_zurueck": hole_zurueck,
         "protokoll": protokoll,
         "statistik": statistik,
         "rechnungen": rechnungen,
         "termine": termine}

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