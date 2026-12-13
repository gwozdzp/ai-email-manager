from email_manager.rules import has_protected_word, is_unwanted

DELETABLE = {"werbung", "benachrichtigung"}


def decide(address: str, subject: str, category: str) -> str:
    if category not in DELETABLE:
        return "behalten"
    if has_protected_word(subject) or not is_unwanted(address):
        return "prüfen"
    return "vorschlagen"