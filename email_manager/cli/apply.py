from email_manager.storage import approved_open, mark_moved
from email_manager.mail.trash import move_to_trash


def apply_approved() -> None:
    expected = approved_open(limit=5000)
    for sender, subject in expected.values():
        print(f"{sender[:35]:35} | {subject[:40]}")

    if expected and input(f"{len(expected)} verschieben? Tippe JA: ") == "JA":
        moved = move_to_trash(expected)
        mark_moved(moved)
        print("Verschoben:", len(moved))