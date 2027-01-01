import json
import os
import subprocess
import sys
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Final, Protocol

import pytest

from tests.utils.transcripts import (
    Record,
    create_claude_command,
    create_codex_command,
    write_transcript,
)

SKILLS: Final[Path] = Path(__file__).parents[2] / ".agents" / "skills"


class AskToContinue(Protocol):
    """The end-of-task hook, answering why a turn should go on, if it should."""

    def __call__(
        self,
        transcript: list[Record],
        *,
        notes: Record | None = None,
        encoding: str = "utf-8",
        continued: bool = False,
    ) -> str | None:
        """Return why the turn should go on, or None when it may end."""

        ...


@pytest.fixture
def session() -> str:
    """Provide the ID of a Claude Code session."""

    return "00000000-0000-4000-8000-000000000001"


@pytest.fixture
def codex_session() -> str:
    """Provide the ID of a Codex session."""

    return "00000000-0000-4000-8000-000000000002"


@pytest.fixture
def run_script(tmp_path: Path) -> Callable[..., str]:
    """Provide a call that runs a skill's script in a home folder of its own."""

    def _run(script: str, *arguments: str, stdin: str = "") -> str:
        """Return what the script prints."""

        environment = {
            **os.environ,
            "HOME": str(tmp_path),
            "USERPROFILE": str(tmp_path),
            "CLAUDE_CONFIG_DIR": str(tmp_path / "claude"),
            "CODEX_HOME": str(tmp_path / "codex"),
            "XDG_STATE_HOME": str(tmp_path / "state"),
        }

        return subprocess.run(
            [sys.executable, str(SKILLS / script), *arguments],
            input=stdin,
            stdout=subprocess.PIPE,
            encoding="utf-8",
            env=environment,
            check=True,
        ).stdout

    return _run


@pytest.fixture
def ask_to_continue(tmp_path: Path, session: str, run_script: Callable[..., str]) -> AskToContinue:
    """Provide the end-of-task hook, run as an agent runs it when a turn ends."""

    def _ask(
        transcript: list[Record],
        *,
        notes: Record | None = None,
        encoding: str = "utf-8",
        continued: bool = False,
    ) -> str | None:
        """Return why the turn should go on, or None when it may end."""

        path = tmp_path / "session.jsonl"
        write_transcript(path, transcript)

        if notes is not None:
            ledgers = tmp_path / "state" / "agent-ledgers"
            ledgers.mkdir(parents=True)

            (ledgers / "seeds.json").write_text(json.dumps({"session": session, **notes}), encoding=encoding)
            (ledgers / "damaged.json").write_bytes(b"\xff\xfe\x00")

        event = {
            "session_id": session,
            "transcript_path": str(path),
            "stop_hook_active": continued,
        }

        output = run_script("process-ledger/scripts/end_of_task.py", stdin=json.dumps(event))

        if not output:
            return None

        answer = json.loads(output)
        assert answer["decision"] == "block"

        return answer["reason"]

    return _ask


@pytest.fixture
def garden(tmp_path: Path) -> Path:
    """Provide a project with a second worktree outside its folder, `greenhouse`."""

    project = tmp_path / "herb garden"
    (project / "beds").mkdir(parents=True)

    for arguments in (
        ["init", "--quiet", str(project)],
        ["-C", str(project), "-c", "user.name=Ada", "-c", "user.email=ada@example.com"]
        + ["commit", "--quiet", "--allow-empty", "--message", "Plant"],
        ["-C", str(project), "worktree", "add", "--quiet", str(tmp_path / "greenhouse")],
    ):
        subprocess.run(["git", *arguments], check=True)

    return project


@pytest.fixture
def survey(
    tmp_path: Path, garden: Path, session: str, codex_session: str, run_script: Callable[..., str]
) -> Callable[..., str]:
    """Provide the slow-command survey over both agents in a project and Codex in another."""

    started = datetime.now(UTC) - timedelta(hours=1)

    write_transcript(
        tmp_path / "claude" / "projects" / "garden" / f"{session}.jsonl",
        [
            *create_claude_command(
                "one", "Bash", "pytest tests → all", started, timedelta(seconds=90), garden / "beds"
            ),
            *create_claude_command(
                "two",
                "PowerShell",
                "python.exe -m ruff.exe check",
                started,
                timedelta(seconds=60),
                garden.parent / "greenhouse",
            ),
        ],
    )

    write_transcript(
        tmp_path / "codex" / "sessions" / f"rollout-{codex_session}.jsonl",
        [
            {"payload": {"session_id": codex_session}},
            create_codex_command("cargo build", started, timedelta(seconds=30), garden),
            create_codex_command("swift build", started, timedelta(seconds=20), tmp_path / "orchard"),
        ],
    )

    def _survey(*arguments: str) -> str:
        """Return the survey's report."""

        return run_script("self-improvement-protocol/scripts/find_slow_commands.py", *arguments)

    return _survey
