import re
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

LOG = Path(__file__).parent.parent.parent / "data" / "actions.log"
LINE = re.compile(r"^(\d{4}-\d{2}-\d{2}) \S+ (Erledigt|Zurückgeholt): (\d+)")


def summary(days: int) -> dict:
    """Pro Tag: [verschoben, zurückgeholt]. Liest nur das Log."""
    since = (date.today() - timedelta(days=days)).isoformat()
    per_day = defaultdict(lambda: [0, 0])
    if LOG.exists():
        for line in LOG.read_text(encoding="utf-8").splitlines():
            m = LINE.match(line)
            if m and m.group(1) >= since:
                per_day[m.group(1)][0 if m.group(2) == "Erledigt" else 1] += int(m.group(3))
    return dict(sorted(per_day.items()))