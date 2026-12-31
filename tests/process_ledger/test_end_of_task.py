import pytest

from tests.fixtures.scripts import AskToContinue
from tests.utils.transcripts import (
    CLAUDE_CALL,
    CLAUDE_PROMPT,
    CLAUDE_RESULT,
    CLAUDE_SUMMARY,
    CODEX_CALL,
    CODEX_PROMPT,
    CODEX_SUBAGENT,
    Record,
)


class TestEndOfTask:
    """The hook that asks for the end-of-task review when a turn ends."""

    @pytest.mark.parametrize(
        "transcript",
        [
            pytest.param([CLAUDE_PROMPT, *[CLAUDE_CALL, CLAUDE_RESULT] * 10], id="claude"),
            pytest.param(
                [CLAUDE_PROMPT, *[CLAUDE_CALL] * 5, CLAUDE_SUMMARY, *[CLAUDE_CALL] * 5],
                id="compacted",
            ),
            pytest.param([CODEX_PROMPT, *[CODEX_CALL] * 10], id="codex"),
        ],
    )
    def test_missing_notes(
        self, ask_to_continue: AskToContinue, session: str, transcript: list[Record]
    ) -> None:
        """Test that a turn that did a task's work without notes is asked for them."""

        reason = ask_to_continue(transcript)

        assert reason is not None
        assert session in reason

    @pytest.mark.parametrize(
        "transcript",
        [
            pytest.param([CLAUDE_PROMPT, *[CLAUDE_CALL] * 9], id="short"),
            pytest.param(
                [CLAUDE_PROMPT, *[CLAUDE_CALL] * 10, CLAUDE_PROMPT, CLAUDE_CALL],
                id="earlier_turn",
            ),
            pytest.param([CODEX_SUBAGENT, CODEX_PROMPT, *[CODEX_CALL] * 10], id="subagent"),
        ],
    )
    def test_no_task(self, ask_to_continue: AskToContinue, transcript: list[Record]) -> None:
        """Test that a short turn, an earlier turn's work and a subagent end unasked."""

        assert ask_to_continue(transcript) is None

    @pytest.mark.parametrize(
        ("covers", "missing"),
        [
            pytest.param([], "these: Sort; Label.", id="none_covered"),
            pytest.param(["Sort"], "these: Label.", id="one_covered"),
        ],
    )
    def test_missing_look_back(self, ask_to_continue: AskToContinue, covers: list[str], missing: str) -> None:
        """Test that finished steps the look-back leaves out are named."""

        plan = [{"step": step, "status": "done"} for step in ("Sort", "Label")]
        reason = ask_to_continue([CLAUDE_PROMPT], notes={"plan": plan, "look_back": {"covers": covers}})

        assert reason is not None
        assert missing in reason

    @pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "utf-16"])
    def test_reviewed(self, ask_to_continue: AskToContinue, encoding: str) -> None:
        """Test that a reviewed task ends, whichever encoding a shell saved its notes in."""

        notes: Record = {
            "plan": [{"step": "Sort", "status": "done"}],
            "look_back": {"covers": ["Sort"]},
        }

        assert ask_to_continue([CLAUDE_PROMPT, *[CLAUDE_CALL] * 10], notes=notes, encoding=encoding) is None

    def test_blocked_step(self, ask_to_continue: AskToContinue) -> None:
        """Test that a task waiting on a blocked step ends unasked."""

        plan = [
            {"step": "Sort", "status": "done"},
            {"step": "Plant", "status": "blocked"},
        ]

        assert ask_to_continue([CLAUDE_PROMPT], notes={"plan": plan}) is None

    def test_already_continued(self, ask_to_continue: AskToContinue) -> None:
        """Test that a turn the hook continued once ends."""

        assert ask_to_continue([CLAUDE_PROMPT, *[CLAUDE_CALL] * 10], continued=True) is None
