import sys

from email_manager.ai.extractor import extract_invoice
from email_manager.mail.body import fetch_text

print(extract_invoice(fetch_text(int(sys.argv[1]))))