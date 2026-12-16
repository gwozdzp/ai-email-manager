import random
from collections import defaultdict

from email_manager.storage import approve, keep_sender, open_proposals


def review() -> None:
    groups = defaultdict(list)
    for address, uid, category, subject in open_proposals():
        groups[address].append((uid, category, subject))

    for address, mails in sorted(groups.items(), key=lambda g: -len(g[1])):
        print(f"\n{address}: {len(mails)} Mails")
        answer = "m"
        while answer == "m":
            for _, category, subject in random.sample(mails, min(5, len(mails))):
                print(f"  [{category}] {subject[:70]}")
            answer = input("j=freigeben  m=mehr  n=behalten  q=Ende: ").strip().lower()
        if answer == "q":
            break
        if answer == "j":
            approve([uid for uid, _, _ in mails])
            print("  Vorgemerkt.")
        if answer == "n":
            keep_sender(address)
            print("  Wird künftig behalten.")