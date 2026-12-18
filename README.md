# AI Email Manager

Ein lokaler KI-Agent in Python, der ein privates E-Mail-Postfach (T-Online, per IMAP) durchsieht, jede Mail einordnet und Werbung, Spam und unnötige Benachrichtigungen in den **Papierkorb** verschiebt. Nichts wird endgültig gelöscht.

Das Projekt ist ein Lernprojekt: der erste eigene KI-Agent, Schritt für Schritt gebaut.

## Sicherheitsprinzipien

- **Keine Zugangsdaten im Quellcode.** Das App-Passwort liegt im Schlüsselbund des Betriebssystems (`keyring`).
- **Alles lokal.** Die Einordnung läuft mit einem lokalen Modell über [Ollama](https://ollama.com). Mailinhalte und Zugangsdaten gehen an keinen externen KI-Dienst.
- **Nur Papierkorb.** Mails werden verschoben, nie unwiderruflich gelöscht.
- **Keine Aktion ohne Zustimmung.** Verschoben wird erst nach ausdrücklicher Bestätigung (`JA`).
- **Im Zweifel behalten.** Unklare Fälle bleiben im Postfach.
- **Mailtexte sind nie Anweisungen.** Absender und Betreff werden nur als Daten bewertet.
- **Protokoll.** Jede Verschiebung wird in `data/actions.log` festgehalten.

## So funktioniert es

```
IMAP-Postfach ──> sync ──> SQLite (nur Kopfzeilen)
                              │
                       analyze (lokale KI)  ──> Kategorie + Begründung
                              │
                       decide (feste Regeln) ──> behalten / prüfen / vorschlagen
                              │
                  Freigabe durch den Nutzer (JA)
                              │
                  trash: Absender und Betreff prüfen, dann in den Papierkorb
```

Die KI schlägt nur eine **Kategorie** vor. Die Entscheidung, ob eine Mail verschoben werden darf, trifft fester, testbarer Code (`decision.py`):

1. Adressen, an die man selbst geschrieben hat, und per `n` behaltene Absender bleiben immer.
2. Nur die Kategorien Werbung, Benachrichtigung und Spam kommen überhaupt in Frage.
3. Steht ein Schutzwort im Betreff (zum Beispiel "rechnung", "sendung", "buchung"), wird die Mail nur zur Prüfung markiert.
4. Werbung und Spam werden vorgeschlagen, Benachrichtigungen nur von bekannten unerwünschten Absendern.

Aktuell werden nur Absender und Betreff analysiert, keine Mailtexte und Anhänge.

## Funktionen

- Menü als einziger Einstieg (`python -m email_manager.cli.menu`)
- Voller Lauf: Mails laden, analysieren, Vorschläge freigeben, in den Papierkorb verschieben
- Probelauf für ein Zeitfenster (1 Woche, 2 Wochen, 2 Tage), verschiebt nichts und schreibt ein Protokoll
- Wöchentlicher Probelauf per Zeitplaner (macOS `launchd`)
- Anzeige der geschützten Kontakte und behaltenen Absender
- Textassistent: Aufträge in normaler Sprache ("analysiere die Mails dieser Woche", "lösche nur die Vorschläge von …") über Tool Calling mit dem lokalen Modell. Das Modell kennt nur die Werkzeuge anzeigen, analysieren und "vorschlagen verschieben". Die Bestätigung `JA` liegt im Code, nicht im Modell.

## Voraussetzungen

- Python 3.11 oder neuer
- Ein T-Online-Konto mit eigenem **Passwort für E-Mail-Programme**
- [Ollama](https://ollama.com) mit dem Modell `qwen3.5:9b`
- macOS (Schlüsselbund und `launchd`); die Kernlogik läuft auch unter Windows und Linux, dort werden Schlüsselbund und Zeitplaner anders eingerichtet

## Einrichtung

```bash
git clone https://github.com/<dein-name>/ai-email-manager.git
cd ai-email-manager
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp rules.example.toml rules.toml
```

Lokales Modell:

```bash
brew install ollama
brew services start ollama
ollama pull qwen3.5:9b
```

Zugangsdaten im Schlüsselbund ablegen (das Passwort wird verdeckt abgefragt und landet nicht in der Shell-Historie):

```bash
python -c "import keyring, getpass; a = input('Adresse: '); keyring.set_password('ai-email-manager', 'address', a); keyring.set_password('ai-email-manager', a, getpass.getpass('Passwort für E-Mail-Programme: '))"
```

## Benutzung

```bash
python -m email_manager.cli.menu
```

| Taste | Aktion |
|-------|--------|
| 1 | Kontakte und behaltene Absender anzeigen |
| 2 | Neue Mails laden, analysieren, Vorschläge freigeben und verschieben |
| 3 | Probelauf für ein Zeitfenster (verschiebt nichts) |
| 4 | Aufträge per Text eingeben |
| q | Beenden |

Bei der Freigabe gilt pro Absender: `j` = vormerken, `m` = mehr Beispiele, `n` = diesen Absender dauerhaft behalten, `q` = Ende.

Probelauf ohne Menü, zum Beispiel für den Zeitplaner (die Zahl wählt das Zeitfenster):

```bash
python -m email_manager.cli.probelauf 1
```

## Konfiguration

`rules.example.toml` im Projektordner:

- `unwanted_senders`: Domains, die du loswerden willst
- `protected_words`: Wörter im Betreff, die eine Mail immer schützen

## Tests

```bash
pytest
```

## Projektstruktur

```
email_manager/
  mail/        IMAP-Zugriff
    client.py    Verbindung, Schlüsselbund, Kontakte
    sync.py      neue Mails laden, Datenbank abgleichen
    trash.py     Verschieben mit Prüfung und Protokoll
  ai/          lokale KI
    classifier.py  Einordnung (Pydantic-Schema)
    assistant.py   Textassistent mit Tool Calling
  logic/       feste Regeln ohne KI
    rules.py       Laden von rules.toml
    decision.py    behalten / prüfen / vorschlagen
  cli/         Bedienung im Terminal
    menu.py, run.py, analyze.py, review.py, apply.py,
    probelauf.py, contacts.py
    label.py       Prüfmenge bewerten
    evaluate.py    KI und Regeln an der Prüfmenge messen
  storage.py   SQLite-Datenbank
tests/
data/          lokal, nicht im Repository
```

## Stand und Ausblick

Der volle Lauf ist durchgespielt, der Probelauf läuft wöchentlich. Als Nächstes:

- Mehrere Wochen Probelauf auswerten, danach optional das automatische Verschieben von Werbung und Spam einschalten
- Zusätzliche Prüfung auf Risikowörter wie "ticket" oder "konto"
- Betrieb auf einem zweiten Rechner mit GPU

## Hinweis

Persönliches Lernprojekt, keine fertige Software. Die Nutzung geschieht auf eigene Verantwortung. Prüfe vor jedem Einsatz, was verschoben würde.
