from email_manager.classifier import classify
from email_manager.decision import decide
from email_manager.rules import is_unwanted
from email_manager.storage import open_mails, save_analysis

LIMIT = 20

todo = [m for m in open_mails() if is_unwanted(m[2])]

for number, (uid, sender, address, subject) in enumerate(todo, 1):
    verdict = classify(sender, subject)
    decision = decide(address, subject, verdict.category)
    save_analysis(uid, verdict.category, verdict.reason, decision)
    print(f"{number}/{len(todo)} {decision:12} {subject[:50]}")