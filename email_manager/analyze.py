from email_manager.ai.classifier import classify
from email_manager.logic.decision import decide
from email_manager.mail_client import sent_addresses
from email_manager.storage import kept_senders, open_mails, save_analysis


def analyze(limit: int | None = None) -> None:
    todo = open_mails()
    if limit:
        todo = todo[-limit:]

    contacts = sent_addresses() | kept_senders()
    print("Geschützte Kontakte und Absender:", len(contacts))

    for number, (uid, sender, address, subject) in enumerate(todo, 1):
        verdict = classify(sender, subject)
        decision = decide(address, subject, verdict.category, contacts)
        save_analysis(uid, verdict.category, verdict.reason, decision)
        print(f"{number}/{len(todo)} {decision:11} {verdict.category:16} "
              f"{address[:28]} | {subject[:40]}")