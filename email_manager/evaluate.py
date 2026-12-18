from email_manager.ai.classifier import classify
from email_manager.logic.decision import decide
from email_manager.mail_client import sent_addresses
from email_manager.storage import gold_rows


def evaluate() -> None:
    rows = gold_rows()
    contacts = sent_addresses()
    wrong_delete, missed, ok = [], [], 0
    for number, (sender, address, subject, should_delete) in enumerate(rows, 1):
        category = classify(sender, subject).category
        decision = decide(address, subject, category, contacts)
        proposed = decision == "vorschlagen"
        if proposed and not should_delete:
            wrong_delete.append((address, subject, category))
        elif should_delete and not proposed:
            missed.append((address, subject, category, decision))
        else:
            ok += 1
        print(f"{number}/{len(rows)}", end="\r")

    print(f"\n{len(rows)} Mails geprüft, {ok} richtig.")
    print(f"\nGEFÄHRLICH (fälschlich vorgeschlagen): {len(wrong_delete)}")
    for address, subject, category in wrong_delete:
        print(f"- [{category}] {address} | {subject[:50]}")
    print(f"\nVerpasst (hätte weg gedurft): {len(missed)}")
    for address, subject, category, decision in missed:
        print(f"- [{category}/{decision}] {address} | {subject[:50]}")


if __name__ == "__main__":
    evaluate()