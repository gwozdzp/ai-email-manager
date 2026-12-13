from collections import Counter

from email_manager.rules import evaluate, is_unwanted
from email_manager.storage import load_mails

import random

results = [(a, s, *evaluate(a, s)) for a, s in load_mails()]
print(Counter(decision for _, _, decision, _ in results))

print("\nGeschützt trotz unerwünschtem Absender:")
saved = [r for r in results
         if is_unwanted(r[0]) and r[2] == "behalten"]
print(len(saved), "Mails, Beispiele:")
for address, subject, _, reason in saved[-15:]:
    print(f"- {address} | {subject} | {reason}")

proposals = [(a, s) for a, s, decision, _ in results
             if decision == "vorschlagen"]

print("\nVorschläge je Absender:")
for address, count in Counter(a for a, _ in proposals).most_common():
    print(f"{count:5}  {address}")

print("\nZufallsstichprobe:")
for address, subject in random.sample(proposals, min(30, len(proposals))):
    print(f"- {address} | {subject}")

RISK_WORDS = ("code", "ticket", "flug", "flight", "einladung",
              "kauf", "purchase", "konto", "account")

risky = [(a, s) for a, s in proposals
         if any(w in s.casefold() for w in RISK_WORDS)]

print("\nRisikofälle:", len(risky))
for address, subject in risky:
    print(f"- {address} | {subject}")