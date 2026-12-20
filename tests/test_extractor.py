from datetime import datetime

from email_manager.ai.extractor import Rechnung, Termin, _check, _check_event

JETZT = datetime(2026, 12, 20, 12, 0)


def test_termin_ohne_beginn_wird_verworfen():
    assert _check_event(Termin(beginn=""), JETZT) is None


def test_vergangener_termin_wird_verworfen():
    assert _check_event(Termin(beginn="2026-07-21T10:00"), JETZT) is None


def test_kuenftiger_termin_bleibt_und_falsches_ende_faellt_weg():
    t = _check_event(Termin(beginn="2026-12-21T10:00", ende="2026-12-21T09:00"), JETZT)
    assert t is not None and t.ende is None