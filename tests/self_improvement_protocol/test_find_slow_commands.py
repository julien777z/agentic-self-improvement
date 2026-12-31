from collections.abc import Callable
from pathlib import Path


class TestFindSlowCommands:
    """Test that the slow-command survey reads both agents' sessions."""

    def test_ranked_programs(self, survey: Callable[..., str]) -> None:
        """Test that every shell's programs are listed by name, the longest first."""

        table = survey().split("\n\n")[0].splitlines()

        assert [row.split("\t")[0] for row in table[1:]] == [
            "pytest",
            "ruff",
            "cargo build",
        ]

    def test_any_character(self, survey: Callable[..., str]) -> None:
        """Test that a command outside the system's default encoding prints as written."""

        assert "pytest tests → all" in survey()

    def test_one_session(self, survey: Callable[..., str], codex_session: str) -> None:
        """Test that naming a session counts only its commands."""

        output = survey("--session", codex_session)

        assert "cargo build" in output
        assert "pytest" not in output

    def test_one_project(self, survey: Callable[..., str], garden: Path) -> None:
        """Test that naming a project counts only commands run in its folder and worktrees."""

        output = survey("--project", str(garden))

        assert "pytest" in output
        assert "ruff" in output
        assert "cargo build" not in output
