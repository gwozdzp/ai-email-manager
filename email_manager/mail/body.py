import email
from email import policy
from html.parser import HTMLParser

from email_manager.mail.client import _connect


class _HtmlText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def fetch_text(uid: int, max_chars: int = 4000) -> str:
    """Holt den Text einer Mail im Posteingang. Verändert nichts."""
    with _connect() as client:
        client.select_folder("INBOX", readonly=True)
        data = client.fetch([uid], ["BODY.PEEK[]"])
    msg = email.message_from_bytes(data[uid][b"BODY[]"], policy=policy.default)
    part = msg.get_body(preferencelist=("plain", "html"))
    if part is None:
        return ""
    text = part.get_content()
    if part.get_content_type() == "text/html":
        parser = _HtmlText()
        parser.feed(text)
        text = " ".join(parser.parts)
    return " ".join(text.split())[:max_chars]