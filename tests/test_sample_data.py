"""Internal consistency of the sample files themselves."""

import datetime
import re
from pathlib import Path

SAMPLE = Path(__file__).resolve().parent.parent / "sample_data"
DAYS = "Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday"
MONTHS = {"Oct": 10, "Nov": 11, "Dec": 12}


def test_weekday_names_in_the_weekly_files_match_their_2025_dates():
    """The Slack export called 28 October 2025 a Monday; it is a Tuesday."""
    found = 0
    for name in ("meeting_notes.txt", "slack_threads.json"):
        text = (SAMPLE / name).read_text(encoding="utf-8")
        for day, month, number in re.findall(rf"({DAYS})\b[^\n\d]{{0,20}}\b(Oct|Nov|Dec) (\d{{1,2}})", text):
            found += 1
            assert datetime.date(2025, MONTHS[month], int(number)).strftime("%A") == day, (name, day, month, number)
    assert found >= 2
