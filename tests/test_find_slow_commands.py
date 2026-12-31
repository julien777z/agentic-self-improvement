import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Final

SCRIPT: Final[Path] = (
    Path(__file__).parents[1]
    / ".agents/skills/self-improvement-protocol/scripts/find_slow_commands.py"
)

CLAUDE_SESSION: Final[str] = "00000000-0000-4000-8000-000000000001"
CODEX_SESSION: Final[str] = "00000000-0000-4000-8000-000000000002"


def claude_command(message: str, tool: str, command: str, started: datetime, seconds: int) -> list[dict[str, object]]:
    """Return the transcript records of one Claude Code command."""

    return [
        {
            "timestamp": started.isoformat(),
            "cwd": "project",
            "message": {
                "id": message,
                "content": [{"type": "tool_use", "id": f"use-{message}", "name": tool, "input": {"command": command}}],
            },
        },
        {
            "timestamp": (started + timedelta(seconds=seconds)).isoformat(),
            "message": {"content": [{"type": "tool_result", "tool_use_id": f"use-{message}", "content": "done"}]},
        },
    ]


def codex_command(command: str, ended: datetime, seconds: int) -> dict[str, object]:
    """Return the transcript record of one Codex command."""

    return {
        "payload": {
            "completed_at_ms": ended.timestamp() * 1000,
            "item": {
                "type": "CommandExecution",
                "id": "codex-1",
                "cwd": "file:///project",
                "command": ["shell", "-c", command],
                "duration": {"secs": seconds, "nanos": 0},
            },
        }
    }


class FindSlowCommandsTest(unittest.TestCase):
    """The slow-command survey over transcripts of both harnesses."""

    def survey(self, *arguments: str) -> str:
        """Run the script over a Claude Code and a Codex transcript and return what it prints."""

        started = datetime.now(UTC) - timedelta(hours=1)

        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            claude = home / "claude" / "projects" / "sample" / f"{CLAUDE_SESSION}.jsonl"
            codex = home / "codex" / "sessions" / f"rollout-{CODEX_SESSION}.jsonl"

            records = {
                claude: [
                    *claude_command("one", "Bash", "pytest tests → all", started, 90),
                    *claude_command("two", "PowerShell", "python.exe -m ruff.exe check", started, 60),
                ],
                codex: [{"payload": {"session_id": CODEX_SESSION}}, codex_command("cargo build", started, 30)],
            }

            for path, lines in records.items():
                path.parent.mkdir(parents=True)
                path.write_text("".join(f"{json.dumps(line, separators=(',', ':'))}\n" for line in lines), encoding="utf-8")

            environment = {
                **os.environ,
                "HOME": folder,
                "USERPROFILE": folder,
                "CLAUDE_CONFIG_DIR": str(home / "claude"),
                "CODEX_HOME": str(home / "codex"),
            }

            result = subprocess.run(
                [sys.executable, str(SCRIPT), *arguments],
                capture_output=True,
                encoding="utf-8",
                env=environment,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stderr)

        return result.stdout

    def test_reports_each_program_by_time(self) -> None:
        """Every shell's programs are listed by name, the longest first."""

        programs = [line.split("\t")[0] for line in self.survey().split("\n\n")[0].splitlines()[1:]]

        self.assertEqual(programs, ["pytest", "ruff", "cargo build"])

    def test_prints_commands_with_any_character(self) -> None:
        """A command outside the system's default encoding prints as written."""

        self.assertIn("pytest tests → all", self.survey())

    def test_limits_to_one_session(self) -> None:
        """Only the named session's commands are counted."""

        output = self.survey("--session", CODEX_SESSION)

        self.assertIn("cargo build", output)
        self.assertNotIn("pytest", output)


if __name__ == "__main__":
    unittest.main()
