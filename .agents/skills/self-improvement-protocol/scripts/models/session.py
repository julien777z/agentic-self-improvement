from datetime import datetime
from pathlib import Path
from typing import TypedDict


class SessionRecords(TypedDict):
    """One session's transcripts."""

    name: str
    written: datetime
    files: list[Path]
