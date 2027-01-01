from collections.abc import Callable
from pathlib import Path
from subprocess import CalledProcessError

import pytest


class TestFindSlowCommands:
    """Test that the slow-command survey reads both agents' sessions."""

    def test_ranked_programs(self, survey: Callable[..., str]) -> None:
        """Test that every shell's programs are listed by name, the longest first."""

        table = survey().split("\n\n")[0].splitlines()

        assert [row.split("\t")[0] for row in table[1:]] == [
            "pytest",
            "ruff",
            "cargo build",
            "swift",
            "zig",
        ]

    def test_any_character(self, survey: Callable[..., str]) -> None:
        """Test that a command outside the system's default encoding prints as written."""

        assert "pytest tests → all" in survey()

    def test_one_session(self, survey: Callable[..., str], codex_session: str) -> None:
        """Test that naming a session counts only its commands."""

        table = survey("--session", codex_session).split("\n\n")[0].splitlines()

        assert [row.split("\t")[0] for row in table[1:]] == ["cargo build", "swift"]

    def test_unknown_session(self, survey: Callable[..., str], capfd: pytest.CaptureFixture[str]) -> None:
        """Test that naming a session without a transcript fails and says so."""

        with pytest.raises(CalledProcessError):
            survey("--session", "00000000-0000-4000-8000-000000000009")

        assert "No transcript" in capfd.readouterr().err

    def test_folder(self, survey: Callable[..., str], codex_session: str, tmp_path: Path) -> None:
        """Test that a command's folder prints as the system writes it."""

        assert f"\t{tmp_path / 'herb garden'}\t" in survey("--session", codex_session)
