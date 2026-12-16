from email_manager.mail_client import sent_addresses

contacts = sorted(sent_addresses())
print(len(contacts), "geschützte Kontakte:")
for address in contacts:
    print(" ", address)