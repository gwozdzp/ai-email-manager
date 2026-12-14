from email_manager.decision import decide

AD = "a@payback.de"


def test_rechnung_bleibt():
    assert decide(AD, "Hallo", "rechnung") == "behalten"

def test_werbung_bekannter_absender():
    assert decide(AD, "30% Rabatt", "werbung") == "vorschlagen"

def test_schutzwort_wird_geprueft():
    assert decide(AD, "10% auf deine Bestellung", "werbung") == "prüfen"

def test_kontakt_bleibt():
    assert decide(AD, "Angebot", "werbung", {AD}) == "behalten"