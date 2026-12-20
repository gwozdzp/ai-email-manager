from email_manager.ai.extractor import Rechnung, _check


def test_unsinniger_betrag_wird_verworfen():
    assert _check(Rechnung(ist_rechnung=True, betrag=-5)).betrag is None
    assert _check(Rechnung(ist_rechnung=True, betrag=5_000_000)).betrag is None


def test_ungueltiges_datum_wird_verworfen():
    assert _check(Rechnung(ist_rechnung=True, faellig_am="morgen")).faellig_am is None
    assert _check(Rechnung(ist_rechnung=True, faellig_am="2026-12-31")).faellig_am == "2026-12-31"


def test_waehrung_wird_vereinheitlicht():
    assert _check(Rechnung(ist_rechnung=True, waehrung="€")).waehrung == "EUR"