import ssl
from dataclasses import dataclass
from email import message_from_bytes, policy
from email.utils import getaddresses

import keyring
from imapclient import IMAPClient

SERVICE = "ai-email-manager"
HOST = "secureimap.t-online.de"


@dataclass
class MailHeader:
    uid: int
    date: str
    sender: str
    subject: str


def _connect() -> IMAPClient:
    address = keyring.get_password(SERVICE, "address")
    if not address:
        raise RuntimeError("Adresse fehlt im Schlüsselbund.")
    password = keyring.get_password(SERVICE, address)
    if not password:
        raise RuntimeError("Passwort fehlt im Schlüsselbund.")
    client = IMAPClient(HOST, port=993,
                        ssl_context=ssl.create_default_context())
    client.login(address, password)
    return client


def _clean(value) -> str:
    return "".join(c for c in str(value or "") if c.isprintable())


def _parse(uid, raw) -> MailHeader:
    try:
        msg = message_from_bytes(raw, policy=policy.default)
        return MailHeader(uid, _clean(msg["Date"]),
                          _clean(msg["From"]),
                          _clean(msg["Subject"]))
    except Exception:
        return MailHeader(uid, "", "", "(Kopfzeile nicht lesbar)")


def fetch_new(known: set[int], batch_size: int = 500):
    with _connect() as client:
        client.select_folder("INBOX", readonly=True)
        new = [u for u in client.search(["ALL"]) if u not in known]
        for i in range(0, len(new), batch_size):
            batch = new[i:i + batch_size]
            data = client.fetch(batch, ["BODY.PEEK[HEADER]"])
            yield [_parse(u, data[u][b"BODY[HEADER]"])
                   for u in batch if u in data]

def server_info():
    with _connect() as client:
        return client.has_capability("MOVE"), client.list_folders()

def uid_validity() -> int:
    with _connect() as client:
        info = client.select_folder("INBOX", readonly=True)
        return info[b"UIDVALIDITY"]

def sent_addresses() -> set[str]:
    found = set()
    with _connect() as client:
        for folder in ("INBOX.Sent", "INBOX.Sent Messages"):
            client.select_folder(folder, readonly=True)
            uids = client.search(["ALL"])
            for i in range(0, len(uids), 200):
                data = client.fetch(uids[i:i + 200], ["BODY.PEEK[HEADER]"])
                for raw in data.values():
                    msg = message_from_bytes(raw[b"BODY[HEADER]"])
                    values = msg.get_all("To", []) + msg.get_all("Cc", [])
                    pairs = getaddresses([str(v) for v in values])
                    found.update(a.lower() for _, a in pairs if a)
    return found

def server_uids() -> set[int]:
    with _connect() as client:
        client.select_folder("INBOX", readonly=True)
        return set(client.search(["ALL"]))