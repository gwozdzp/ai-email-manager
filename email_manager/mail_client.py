import ssl
import keyring
from imapclient import IMAPClient

SERVICE = "ai-email-manager"
HOST = "secureimap.t-online.de"

def count_inbox() -> int:
    address = keyring.get_password(SERVICE, "address")
    password = keyring.get_password(SERVICE, address)
    if not address:
        raise RuntimeError("E-Mail-Adresse fehlt im Schlüsselbund.")
    if not password:
        raise RuntimeError("Passwort fehlt im Schlüsselbund.")
    context = ssl.create_default_context()

    with IMAPClient(HOST, port=993, ssl_context=context) as client:
        client.login(address, password)
        info = client.select_folder("INBOX", readonly=True)
        return info[b"EXISTS"]