from email_manager.mail_client import fetch_new
from email_manager.storage import known_uids, save_mails

for batch in fetch_new(known_uids()):
    print("Gespeichert:", save_mails(batch))