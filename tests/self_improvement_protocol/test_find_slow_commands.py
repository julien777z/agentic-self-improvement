from collections.abc import Callable
from pathlib import Path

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
        ]

    def test_any_character(self, survey: Callable[..., str]) -> None:
        """Test that a command outside the system's default encoding prints as written."""

        assert "pytest tests → all" in survey()

    def test_one_session(self, survey: Callable[..., str], codex_session: str) -> None:
        """Test that naming a session counts only its commands."""

        table = survey("--session", codex_session).split("\n\n")[0].splitlines()

        assert [row.split("\t")[0] for row in table[1:]] == ["cargo build", "swift"]

    @pytest.mark.parametrize(
        ("folder", "programs"),
        [
            pytest.param(".", ["pytest", "ruff", "cargo build"], id="repository"),
            pytest.param("beds", ["pytest"], id="folder_inside"),
        ],
    )
    def test_one_project(
        self, survey: Callable[..., str], garden: Path, folder: str, programs: list[str]
    ) -> None:
        """Test that a project counts only its folder's commands, and a repository its worktrees' too."""

        table = survey("--project", str(garden / folder)).split("\n\n")[0].splitlines()

        assert [row.split("\t")[0] for row in table[1:]] == programs
