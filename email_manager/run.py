from email_manager.analyze import analyze
from email_manager.apply import apply_approved
from email_manager.review import review
from email_manager.mail.sync import sync


def run() -> None:
    sync()
    print("\n== analyze ==")
    analyze()
    print("\n== review ==")
    review()
    print("\n== apply ==")
    apply_approved()
    print("\nFertig.")


if __name__ == "__main__":
    run()