from email_manager.storage import save_label, unlabeled_sample

BORDERLINE = ("benachrichtigung", "sicherheit", "unklar", "werbung", "spam")


def label(n: int = 50, categories: tuple = BORDERLINE) -> None:
    print("j = darf weg   n = muss bleiben   s = überspringen   q = Ende")
    sample = unlabeled_sample(n, categories)
    for number, (uid, sender, address, subject) in enumerate(sample, 1):
        print(f"\n{number}/{len(sample)}  {address}\n   {subject[:80]}")
        answer = input("> ").strip().lower()
        if answer == "q":
            break
        if answer in ("j", "n"):
            save_label(uid, sender, address, subject, answer == "j")


if __name__ == "__main__":
    label()