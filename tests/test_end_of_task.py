import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Final

SCRIPT: Final[Path] = Path(__file__).parents[1] / ".agents/skills/process-ledger/scripts/end_of_task.py"
SESSION: Final[str] = "00000000-0000-4000-8000-000000000003"
CLAUDE_PROMPT: Final[dict[str, object]] = {"type": "user", "message": {"content": "Sort the seed packets"}}
CLAUDE_CALL: Final[dict[str, object]] = {"type": "assistant", "message": {"content": [{"type": "tool_use"}]}}
CLAUDE_SUMMARY: Final[dict[str, object]] = {**CLAUDE_PROMPT, "isCompactSummary": True}
CLAUDE_RESULT: Final[dict[str, object]] = {"type": "user", "message": {"content": [{"type": "tool_result"}]}}
CODEX_PROMPT: Final[dict[str, object]] = {"payload": {"type": "task_started"}}
CODEX_CALL: Final[dict[str, object]] = {"payload": {"type": "function_call"}}
CODEX_SUBAGENT: Final[dict[str, object]] = {"payload": {"thread_source": "subagent"}}


class EndOfTaskTest(unittest.TestCase):
    """The hook that asks for the end-of-task review when a turn ends."""

    def reason(
        self,
        transcript: list[dict[str, object]],
        notes: dict[str, object] | None = None,
        continued: bool = False,
        encoding: str = "utf-8",
    ) -> str:
        """Run the hook as an agent does and return why it asks to continue, or nothing."""

        with tempfile.TemporaryDirectory() as folder:
            state = Path(folder)
            path = state / "session.jsonl"
            path.write_text(
                "".join(f"{json.dumps(line, separators=(',', ':'))}\n" for line in transcript), encoding="utf-8"
            )

            if notes is not None:
                (state / "agent-ledgers").mkdir()
                (state / "agent-ledgers" / "seeds.json").write_text(json.dumps(notes), encoding=encoding)
                (state / "agent-ledgers" / "damaged.json").write_bytes(b"\xff\xfe\x00")

            event = {"session_id": SESSION, "transcript_path": str(path), "stop_hook_active": continued}
            result = subprocess.run(
                [sys.executable, str(SCRIPT)],
                input=json.dumps(event),
                capture_output=True,
                encoding="utf-8",
                env={**os.environ, "XDG_STATE_HOME": folder},
                check=True,
            )

        if not result.stdout:
            return ""

        output = json.loads(result.stdout)

        self.assertEqual(output["decision"], "block")

        return str(output["reason"])

    def test_asks_for_notes_after_a_task(self) -> None:
        """A turn that did a task's work without notes is asked for them, in either agent."""

        for transcript in (
            [CLAUDE_PROMPT, *[CLAUDE_CALL, CLAUDE_RESULT] * 10],
            [CLAUDE_PROMPT, *[CLAUDE_CALL] * 5, CLAUDE_SUMMARY, *[CLAUDE_CALL] * 5],
            [CODEX_PROMPT, *[CODEX_CALL] * 10],
        ):
            with self.subTest(transcript=transcript[0], length=len(transcript)):
                self.assertIn(SESSION, self.reason(transcript))

    def test_lets_small_and_delegated_work_end(self) -> None:
        """A short turn, an earlier turn's work and a subagent end without a question."""

        for transcript in (
            [CLAUDE_PROMPT, *[CLAUDE_CALL] * 9],
            [CLAUDE_PROMPT, *[CLAUDE_CALL] * 10, CLAUDE_PROMPT, CLAUDE_CALL],
            [CODEX_SUBAGENT, CODEX_PROMPT, *[CODEX_CALL] * 10],
        ):
            with self.subTest(transcript=transcript[0], length=len(transcript)):
                self.assertEqual(self.reason(transcript), "")

    def test_asks_for_the_look_back_once_every_step_is_done(self) -> None:
        """Finished steps the look-back leaves out are named, and nothing else is."""

        done = [{"step": "Sort", "status": "done"}, {"step": "Label", "status": "done"}]
        cases = (
            ({"plan": done}, "Sort; Label"),
            ({"plan": done, "look_back": {"covers": ["Sort"]}}, "these: Label."),
            ({"plan": done, "look_back": {"covers": ["Sort", "Label"]}}, ""),
            ({"plan": [*done, {"step": "Plant", "status": "blocked"}]}, ""),
        )

        for notes, expected in cases:
            with self.subTest(notes=notes):
                reason = self.reason([CLAUDE_PROMPT, *[CLAUDE_CALL] * 10], {"session": SESSION, **notes})

                self.assertIn(expected, reason)
                self.assertEqual(bool(reason), bool(expected))

    def test_reads_notes_in_any_encoding(self) -> None:
        """Notes a Windows shell saved count, and a damaged file beside them changes nothing."""

        notes: dict[str, object] = {
            "session": SESSION,
            "plan": [{"step": "Sort", "status": "done"}],
            "look_back": {"covers": ["Sort"]},
        }

        for encoding in ("utf-8", "utf-8-sig", "utf-16"):
            with self.subTest(encoding=encoding):
                self.assertEqual(self.reason([CLAUDE_PROMPT, *[CLAUDE_CALL] * 10], notes, encoding=encoding), "")

    def test_asks_once_per_turn(self) -> None:
        """A turn the hook already continued ends."""

        self.assertEqual(self.reason([CLAUDE_PROMPT, *[CLAUDE_CALL] * 10], continued=True), "")


if __name__ == "__main__":
    unittest.main()
