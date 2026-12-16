from email_manager.analyze import analyze
from email_manager.apply import apply_approved
from email_manager.review import review
from email_manager.sync import sync

sync()

print("\n== analyze ==")
analyze()

print("\n== review ==")
review()

print("\n== apply ==")
apply_approved()

print("\nFertig.")