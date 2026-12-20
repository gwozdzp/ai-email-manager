import re
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

EXPORT_DIR = Path(__file__).parent.parent.parent / "data" / "exports"


def _esc(text: str) -> str:
    text = re.sub(r"[\x00-\x1f\x7f]", " ", text)
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")


def write_ics(events) -> Path | None:
    """Schreibt Termine in eine .ics-Datei unter data/exports/."""
    if not events:
        return None
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0",
             "PRODID:-//ai-email-manager//DE", "CALSCALE:GREGORIAN"]
    for t in events:
        start = datetime.fromisoformat(t.beginn).replace(tzinfo=None)
        end = (datetime.fromisoformat(t.ende).replace(tzinfo=None)
               if t.ende else start + timedelta(hours=1))
        lines += ["BEGIN:VEVENT", f"UID:{uuid.uuid4()}@ai-email-manager",
                  f"DTSTAMP:{stamp}", f"DTSTART:{start:%Y%m%dT%H%M%S}",
                  f"DTEND:{end:%Y%m%dT%H%M%S}", f"SUMMARY:{_esc(t.titel)}"]
        if t.ort:
            lines.append(f"LOCATION:{_esc(t.ort)}")
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    path = EXPORT_DIR / f"termine-{datetime.now():%Y%m%d-%H%M%S}.ics"
    path.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    return path