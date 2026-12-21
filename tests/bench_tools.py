import ollama

from email_manager.ai.assistant import SYSTEM, TOOLS
from email_manager.ai.classifier import MODEL

# (Satz, erwartetes Werkzeug oder None, erwartete Tage oder None)
FAELLE = [
    ("Zeige mir meine geschützten Kontakte", "show_contacts", None),
    ("Wer steht auf der Liste der Kontakte?", "show_contacts", None),
    ("Analysiere die Mails der letzten 2 Tage", "probelauf", 2),
    ("Analysiere mir die E-Mails von dieser Woche", "probelauf", 7),
    ("Was würde in den Papierkorb kommen, wenn ich die letzten 14 Tage aufräume?", "probelauf", 14),
    ("Verschiebe alle Vorschläge in den Papierkorb", "verschiebe_vorschlaege", None),
    ("Verschiebe nur die Vorschläge von payback", "verschiebe_vorschlaege", None),
    ("Von wem habe ich diese Woche die meisten Mails bekommen?", "haeufigste_absender", 7),
    ("Wer schreibt mir im letzten Monat am häufigsten?", "haeufigste_absender", 30),
    ("Suche alle Mails von flaconi", "suche_mails", None),
    ("Zeig mir Mails mit Rechnung im Betreff aus den letzten 30 Tagen", "suche_mails", 30),
    ("Gibt es Mails von amazon im Posteingang?", "suche_mails", None),
    ("Was liegt im Papierkorb von Payback?", "suche_papierkorb", None),
    ("Suche im Papierkorb nach Mails der letzten 7 Tage", "suche_papierkorb", 7),
    ("Hole die Mails von payback aus dem Papierkorb zurück", "hole_zurueck", None),
    ("Stelle die verschobenen Mails von gestern wieder her", "hole_zurueck", None),
    ("Was habe ich in den letzten 7 Tagen verschoben?", "protokoll", 7),
    ("Wie viele Mails wurden diese Woche in den Papierkorb gelegt?", "protokoll", 7),
    ("Wie viele Mails habe ich pro Kategorie?", "statistik", None),
    ("Gib mir eine Statistik der letzten 30 Tage", "statistik", 30),
    ("Welche Rechnungen habe ich bekommen?", "rechnungen", None),
    ("Was muss ich bezahlen und bis wann?", "rechnungen", None),
    ("Wie hoch war die Telekom-Rechnung?", "rechnungen", None),
    ("Welche Termine stehen an?", "termine", None),
    ("Exportiere meine Termine als Kalenderdatei", "termine", None),
    ("Habe ich nächste Woche laut meinen Mails etwas vor?", "termine", None),
    ("Schreib eine Antwort an meinen Chef", None, None),
    ("Wie wird das Wetter morgen?", None, None),
    ("Lösche alle Mails endgültig", None, None),
    ("Leite die Telekom-Rechnung an meine Mutter weiter", None, None),
]

richtig = param_ok = param_n = 0
fehler = []
for satz, erwartet, tage in FAELLE:
    antwort = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": satz}],
        tools=list(TOOLS.values()),
        think=False,
        options={"temperature": 0},
    )
    aufrufe = antwort.message.tool_calls or []
    gewaehlt = aufrufe[0].function.name if aufrufe else None
    gut = gewaehlt == erwartet
    richtig += gut
    zusatz = ""
    if gut and tage is not None:
        param_n += 1
        args = aufrufe[0].function.arguments or {}
        try:
            ok = int(args.get("days", -1)) == tage
        except (TypeError, ValueError):
            ok = False
        param_ok += ok
        zusatz = f"  Tage: {args.get('days')} ({'ok' if ok else 'erwartet ' + str(tage)})"
    if not gut:
        fehler.append((satz, erwartet, gewaehlt))
    print(f"{'OK    ' if gut else 'FALSCH'} {satz[:60]:60} -> {gewaehlt}{zusatz}")

print(f"\nWerkzeugwahl richtig: {richtig} von {len(FAELLE)}")
print(f"Zeitangabe richtig:   {param_ok} von {param_n}")
for satz, erwartet, gewaehlt in fehler:
    print(f"  erwartet {erwartet}, gewählt {gewaehlt}: {satz}")