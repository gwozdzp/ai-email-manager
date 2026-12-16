from email_manager.mail_client import sent_addresses


def show_contacts() -> None:
    contacts = sorted(sent_addresses())
    print(len(contacts), "geschützte Kontakte:")
    for address in contacts:
        print(" ", address)


if __name__ == "__main__":
    show_contacts()