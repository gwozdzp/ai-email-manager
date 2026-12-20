from email_manager.logic.rules import has_protected_word, is_unwanted, is_trusted, has_injection

DELETABLE = {"werbung", "benachrichtigung", "spam"}
SURE = {"werbung", "spam"}


def decide(address: str, subject: str, category: str,
           contacts: set[str] = frozenset()) -> str:
    if address in contacts:
        return "behalten"
    if category not in DELETABLE:
        return "behalten"
    if has_protected_word(subject):
        return "prüfen"
    if category == "spam" and is_trusted(address):
        return "prüfen"
    if has_injection(subject):
        return "prüfen"
    if category in SURE or is_unwanted(address):
        return "vorschlagen"
    return "prüfen"