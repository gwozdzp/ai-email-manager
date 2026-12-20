# AI Email Manager

![Tests](https://github.com/gwozdzp/ai-email-manager/actions/workflows/tests.yml/badge.svg)

Ein persönlicher, lokal laufender KI-Assistent, der ein privates IMAP-Postfach analysiert, aufräumt und Fragen zum Postfach beantwortet. Das Projekt ist ein Lernprojekt und wird Schritt für Schritt ausgebaut.

## Grundsätze

Sicherheit und Datenschutz haben Vorrang vor Komfort.

- Keine Passwörter oder Zugangsdaten im Quellcode oder im Repository. Sie liegen im Schlüsselbund des Betriebssystems.
- Die KI läuft lokal. Mail-Inhalte und Zugangsdaten verlassen den Rechner nicht.
- Nichts wird ohne ausdrückliche Zustimmung verändert. Mails werden nur in den Papierkorb verschoben, nie endgültig gelöscht.
- Im Zweifel bleibt eine Mail erhalten. Kontakte, auf die schon einmal geantwortet wurde, und vom Nutzer behaltene Absender sind immer geschützt.
- Mail-Inhalte gelten als nicht vertrauenswürdig und werden nie als Anweisung behandelt.
- Jede Änderung wird protokolliert und lässt sich rückgängig machen, solange die Mail im Papierkorb liegt.

## Funktionsweise (Überblick)

1. **Laden**: Die Kopfzeilen der Mails (Absender, Betreff, Datum) werden in eine lokale Datenbank übernommen.
2. **Einordnen**: Ein lokales Sprachmodell (über Ollama) ordnet jede Mail einer Kategorie zu.
3. **Entscheiden**: Feste, nachvollziehbare Regeln bestimmen, ob eine Mail behalten, geprüft oder zum Verschieben vorgeschlagen wird. Das Modell allein entscheidet nie.
4. **Freigeben**: Verschoben wird nur nach einer ausdrücklichen Bestätigung durch den Nutzer.

Dazu gibt es einen Textassistenten, der Aufträge in normaler Sprache entgegennimmt und dafür eine begrenzte Auswahl geprüfter Werkzeuge nutzt. Der Assistent führt nur Aktionen aus, die im Code ausdrücklich vorgesehen sind. Bestätigungen werden im Code abgefragt, nicht vom Modell.

## Voraussetzungen

- Python 3
- [Ollama](https://ollama.com) mit einem lokalen Sprachmodell
- Ein IMAP-Postfach mit einem eigenen App-Passwort

## Einrichtung

```bash
git clone https://github.com/gwozdzp/ai-email-manager.git
cd ai-email-manager
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp rules.example.toml rules.toml
```

Zugangsdaten im Schlüsselbund ablegen (nicht in Dateien):

```python
import keyring, getpass
adresse = input("Mail-Adresse: ")
keyring.set_password("ai-email-manager", "address", adresse)
keyring.set_password("ai-email-manager", adresse, getpass.getpass("Passwort: "))
```

## Benutzung

```bash
python -m email_manager.cli.menu
```

Das Menü ist der zentrale Einstieg. Die verfügbaren Funktionen zeigt es selbst an.

## Konfiguration

Persönliche Regeln stehen in `rules.toml`. Die Datei ist lokal und nicht im Repository. `rules.example.toml` dient als Vorlage.

## Tests

```bash
pytest
```

Ergebnisse der Auswertung: [docs/EVALUATION.md](docs/EVALUATION.md)

## Projektstruktur

```
email_manager/
  mail/    Zugriff auf das Postfach
  ai/      Klassifikation und Textassistent
  logic/   Regeln und Entscheidungslogik
  cli/     Kommandozeilen-Einstiege
  storage.py   lokale Datenbank
tests/
```

Lokale Daten (Datenbank, Protokolle) liegen im Ordner `data/` und sind nicht Teil des Repositories.

## Status

In Entwicklung. Der Funktionsumfang wächst schrittweise, der Stand der Arbeit steht in der Git-Historie.
