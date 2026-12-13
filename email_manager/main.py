from email_manager.mail_client import fetch_latest

for mail in fetch_latest():
    print(f"{mail.date}\n  {mail.sender}\n  {mail.subject}\n")