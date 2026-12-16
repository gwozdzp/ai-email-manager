from email_manager.mail_client import sent_addresses
from email_manager.storage import kept_senders


def show_contacts() -> None:
    contacts = sent_addresses()
    print(len(contacts), "Kontakte (dir geschrieben):")
    for address in sorted(contacts):
        print(" ", address)

    kept = kept_senders()
    print(f"\n{len(kept)} behaltene Absender (per n):")
    for address in sorted(kept):
        print(" ", address)


if __name__ == "__main__":
    show_contacts()