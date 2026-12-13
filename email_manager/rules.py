UNWANTED = (
    "eu.playstationmail.net", "facebookmail.com", "de-news.adidas.com",
    "edates.de", "payback.de", "news.dominos.de", "spond.com",
    "ryanairemail.com", "ryanairemail.de", "emailboohooman.com",
    "info.o2.de", "mail-reply.sparwelt.de",
)

PROTECTED_WORDS = (
    "rechnung", "invoice", "zahlung", "beleg", "receipt", "mahnung",
    "bestellung", "your order", "versand", "sendung", "lieferung",
    "vertrag", "kündigung", "buchung", "booking", "reservierung",
    "check-in", "passwort", "password", "sicherheit", "security",
    "bestätig", "confirm", "verification",
)


def is_unwanted(address: str) -> bool:
    domain = address.rpartition("@")[2]
    return any(domain == d or domain.endswith("." + d) for d in UNWANTED)


def evaluate(address: str, subject: str) -> tuple[str, str]:
    for word in PROTECTED_WORDS:
        if word in subject.casefold():
            return "behalten", f"Schutzwort '{word}'"
    if is_unwanted(address):
        return "vorschlagen", "unerwünschter Absender"
    return "behalten", "keine Regel"

def has_protected_word(subject: str) -> bool:
    return any(w in subject.casefold() for w in PROTECTED_WORDS)