from email_manager.mail.client import _connect, _parse
from email_manager.mail.trash import move_to_trash

with _connect() as client:
    client.select_folder("INBOX", readonly=True)
    uids = client.search(["SUBJECT", "AGENT-TEST"])
    data = client.fetch(uids, ["BODY.PEEK[HEADER]"]) if uids else {}

mails = [_parse(u, d[b"BODY[HEADER]"]) for u, d in data.items()]
expected = {m.uid: (m.sender, m.subject)
            for m in mails if m.subject == "AGENT-TEST"}

print("Gefunden:", len(expected))
if len(expected) == 1 and input("Verschieben? Tippe JA: ") == "JA":
    print("Verschoben:", move_to_trash(expected))