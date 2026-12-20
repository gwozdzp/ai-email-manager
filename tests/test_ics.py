from email_manager.ai.extractor import Termin
from email_manager.logic import ics


def test_ics_neutralisiert_zeilenumbrueche(tmp_path, monkeypatch):
    monkeypatch.setattr(ics, "EXPORT_DIR", tmp_path)
    termin = Termin(titel="Hallo\r\nBEGIN:VEVENT", beginn="2026-12-26T15:00")
    pfad = ics.write_ics([termin])
    zeilen = pfad.read_text(encoding="utf-8").splitlines()
    assert zeilen.count("BEGIN:VEVENT") == 1