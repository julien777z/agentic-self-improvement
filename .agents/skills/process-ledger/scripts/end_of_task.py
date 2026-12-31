import json
import logging
import os
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Final

logger = logging.getLogger(__name__)

NOTES: Final[Path] = (
    Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state") / "agent-ledgers"
)
PROMPTS: Final[Path] = Path(__file__).resolve().parent / "prompts"

# A turn with this many tool calls did a task's worth of work.
TASK_CALLS: Final[int] = 10
CHUNK_BYTES: Final[int] = 65536
CLAUDE_INSERTED: Final[tuple[str, ...]] = ("isMeta", "isCompactSummary")
CODEX_CALLS: Final[frozenset[str]] = frozenset({"function_call", "custom_tool_call"})
CODEX_TURN_START: Final[str] = "task_started"
CODEX_SUBAGENT_MARK: Final[bytes] = b'"thread_source":"subagent"'


def json_object(text: str | bytes) -> dict[str, object]:
    """Return the JSON object a text holds, or an empty one."""

    try:
        value: object = json.loads(text)
    except ValueError:
        return {}

    return value if isinstance(value, dict) else {}


def objects(value: object) -> list[dict[str, object]]:
    """Return a JSON list's objects."""

    return [entry for entry in value if isinstance(entry, dict)] if isinstance(value, list) else []


def owned_notes(session: str) -> Iterator[dict[str, object]]:
    """Yield the task notes this session owns."""

    for path in NOTES.glob("*.json"):
        notes = json_object(path.read_bytes())

        if notes.get("session") == session:
            yield notes


def lines_from_end(path: Path) -> Iterator[bytes]:
    """Yield a file's lines, last first."""

    with path.open("rb") as file:
        position = file.seek(0, os.SEEK_END)
        head = b""

        while position > 0:
            size = min(CHUNK_BYTES, position)
            position -= size
            file.seek(position)

            head, *complete = (file.read(size) + head).split(b"\n")

            yield from reversed(complete)

        yield head


def did_a_task(transcript: Path) -> bool:
    """Tell whether the agent did a task's worth of work since the user last wrote, as no subagent does."""

    with transcript.open("rb") as file:
        if CODEX_SUBAGENT_MARK in file.readline():
            return False

    calls = 0

    for line in lines_from_end(transcript):
        record = json_object(line)
        payload, message = record.get("payload"), record.get("message")

        if isinstance(payload, dict):
            if payload.get("type") == CODEX_TURN_START:
                return False

            calls += payload.get("type") in CODEX_CALLS
        elif isinstance(message, dict):
            content = message.get("content")
            kinds = [part.get("type") for part in objects(content)]
            calls += kinds.count("tool_use")

            if (
                record.get("type") == "user"
                and (isinstance(content, str) or "text" in kinds)
                and not any(record.get(flag) for flag in CLAUDE_INSERTED)
            ):
                return False

        if calls >= TASK_CALLS:
            return True

    return False


def unreviewed_steps(notes: dict[str, object]) -> list[str]:
    """Return a finished plan's steps that the look-back doesn't cover."""

    plan = objects(notes.get("plan"))
    look_back = notes.get("look_back")
    covers = look_back.get("covers") if isinstance(look_back, dict) else None
    covered = covers if isinstance(covers, list) else []

    if any(step.get("status") != "done" for step in plan):
        return []

    return [str(step.get("step")) for step in plan if step.get("step") not in covered]


def reason_to_continue(event: dict[str, object]) -> str | None:
    """Return what the agent still owes the task before it ends its turn."""

    session, transcript = event.get("session_id"), event.get("transcript_path")

    if not isinstance(session, str) or event.get("stop_hook_active") is not False:
        return None

    owned = list(owned_notes(session))
    steps = [step for notes in owned for step in unreviewed_steps(notes)]

    if steps:
        return (PROMPTS / "look-back.md").read_text(encoding="utf-8").format(steps="; ".join(steps))

    if owned or not isinstance(transcript, str) or not did_a_task(Path(transcript)):
        return None

    return (PROMPTS / "no-notes.md").read_text(encoding="utf-8").format(session=session)


def main() -> None:
    """Ask the agent to finish its end-of-task review when a turn ends without one."""

    try:
        reason = reason_to_continue(json_object(sys.stdin.buffer.read()))
    except OSError:
        logger.exception("The end-of-task check could not run")

        return

    if reason is not None:
        sys.stdout.write(json.dumps({"decision": "block", "reason": reason.strip()}))


if __name__ == "__main__":
    main()
