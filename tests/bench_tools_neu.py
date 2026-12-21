from tests.bench_lib import run

FAELLE = [
    ("Welche Leute stehen auf meiner Schutzliste?", "show_contacts", None),
    ("Check mal die Mails der letzten drei Tage, aber fass nichts an", "probelauf", 3),
    ("Sortier mal aus, was ich nicht brauche, nur zum Anschauen", "probelauf", None),
    ("Mach den Papierkorb voll mit den Vorschlägen", "verschiebe_vorschlaege", None),
    ("Los, weg mit dem Werbemüll", "verschiebe_vorschlaege", None),
    ("Wer nervt mich am meisten mit Mails?", "haeufigste_absender", None),
    ("Top-Absender der letzten 14 Tage", "haeufigste_absender", 14),
    ("Hab ich was von Zalando bekommen?", "suche_mails", None),
    ("Find die Mail mit dem Betreff Paketankündigung", "suche_mails", None),
    ("Ist die Mail vom Finanzamt noch im Papierkorb?", "suche_papierkorb", None),
    ("Ich hab aus Versehen eine Mail von der Sparkasse gelöscht, hol sie wieder", "hole_zurueck", None),
    ("Was hat der Agent die letzten zwei Wochen gemacht?", "protokoll", 14),
    ("Wie viele Mails sind Werbung und wie viele Spam?", "statistik", None),
    ("Gibt es offene Zahlungen?", "rechnungen", None),
    ("Wann muss ich die Stromrechnung überweisen?", "rechnungen", None),
    ("Was steht in den nächsten Tagen im Kalender laut meinen Mails?", "termine", None),
    ("Hab ich irgendwo einen Zahnarzttermin?", "termine", None),
    ("Formuliere eine Absage für die Einladung", None, None),
    ("Wer hat die Fußball-WM gewonnen?", None, None),
    ("Melde mich bei allen Newslettern ab", None, None),
]

run(FAELLE)