from datetime import datetime
from typing import TypedDict


class CommandRun(TypedDict):
    """The shell commands one agent message ran together, or one command Codex recorded as finished."""

    session: str
    folder: str
    started: datetime
    ended: datetime
    commands: list[str]
    cut_off: bool


class ProgramUse(TypedDict):
    """What the runs of one program took across sessions."""

    program: str
    runs: int
    sessions: int
    minutes: float
    minutes_alone: float
    longest: float
    cut_off: int
