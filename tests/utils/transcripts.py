import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Final

type Record = dict[str, object]

CLAUDE_PROMPT: Final[Record] = {
    "type": "user",
    "message": {"content": "Sort the seed packets"},
}

CLAUDE_SUMMARY: Final[Record] = {**CLAUDE_PROMPT, "isCompactSummary": True}

CLAUDE_CALL: Final[Record] = {
    "type": "assistant",
    "message": {"content": [{"type": "tool_use"}]},
}

CLAUDE_RESULT: Final[Record] = {
    "type": "user",
    "message": {"content": [{"type": "tool_result"}]},
}

CODEX_PROMPT: Final[Record] = {"payload": {"type": "task_started"}}
CODEX_CALL: Final[Record] = {"payload": {"type": "function_call"}}
CODEX_SUBAGENT: Final[Record] = {"payload": {"thread_source": "subagent"}}


def write_transcript(path: Path, records: list[Record]) -> None:
    """Write a transcript as an agent does, one compact JSON record a line."""

    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        "".join(f"{json.dumps(record, separators=(',', ':'))}\n" for record in records),
        encoding="utf-8",
    )


def create_claude_command(
    message: str, tool: str, command: str, started: datetime, took: timedelta, folder: Path
) -> list[Record]:
    """Return the records of one Claude Code command."""

    call = {
        "type": "tool_use",
        "id": f"use-{message}",
        "name": tool,
        "input": {"command": command},
    }

    result = {"type": "tool_result", "tool_use_id": f"use-{message}", "content": "done"}

    return [
        {
            "timestamp": started.isoformat(),
            "cwd": str(folder),
            "message": {"id": message, "content": [call]},
        },
        {"timestamp": (started + took).isoformat(), "message": {"content": [result]}},
    ]


def create_codex_command(command: str, ended: datetime, took: timedelta, folder: Path) -> Record:
    """Return the record of one Codex command."""

    return {
        "payload": {
            "completed_at_ms": ended.timestamp() * 1000,
            "item": {
                "type": "CommandExecution",
                "id": command,
                "cwd": folder.as_uri(),
                "command": ["shell", "-c", command],
                "duration": {"secs": took.seconds, "nanos": 0},
            },
        }
    }
