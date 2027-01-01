import os
import re
from collections import defaultdict
from collections.abc import Iterable, Iterator
from datetime import datetime
from pathlib import Path
from typing import Final

from models.session import SessionRecords

CODEX_PREFIX: Final[str] = "rollout-"
SESSION_ID: Final[str] = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
SESSION_ID_PATTERN: Final[re.Pattern[str]] = re.compile(SESSION_ID)
OWNER_PATTERN: Final[re.Pattern[bytes]] = re.compile(rf'"session_id":\s*"({SESSION_ID})"'.encode())


def record_files() -> Iterator[Path]:
    """Yield Claude Code's and Codex's session transcripts."""

    home = Path.home()
    claude_homes = {Path(os.environ.get("CLAUDE_CONFIG_DIR", home / ".claude")), *home.glob(".claude*")}
    codex_homes = {Path(os.environ.get("CODEX_HOME", home / ".codex")), *home.glob(".codex*")}
    folders = [
        *(path / "projects" for path in claude_homes),
        *(path / name for path in codex_homes for name in ("sessions", "archived_sessions")),
    ]

    for folder in {path.resolve() for path in folders if path.is_dir()}:
        yield from folder.rglob("*.jsonl")


def owning_session(path: Path) -> str:
    """Return the ID of the session a transcript belongs to, else its path."""

    owner: re.Match[bytes] | None = None

    if path.name.startswith(CODEX_PREFIX):
        with path.open("rb") as file:
            owner = OWNER_PATTERN.search(file.readline())

    if owner is not None:
        return owner.group(1).decode()

    named = SESSION_ID_PATTERN.search(str(path))

    return named.group() if named else str(path)


def recent_sessions(
    files: Iterable[Path], since: datetime, current: str | None = None
) -> list[SessionRecords]:
    """Return the sessions written since a time, but the current one, the latest first."""

    grouped: defaultdict[str, dict[Path, float]] = defaultdict(dict)

    for path in files:
        try:
            grouped[owning_session(path)][path] = path.stat().st_mtime
        except FileNotFoundError:
            continue

    sessions = [
        SessionRecords(
            name=name,
            written=datetime.fromtimestamp(max(written.values())).astimezone(),
            files=sorted(written, key=lambda path: written[path], reverse=True),
        )
        for name, written in grouped.items()
        if name != current
    ]

    return sorted(
        (session for session in sessions if session["written"] >= since),
        key=lambda session: session["written"],
        reverse=True,
    )
