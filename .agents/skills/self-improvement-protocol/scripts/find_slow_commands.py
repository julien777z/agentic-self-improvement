import argparse
import json
import logging
import os
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Final
from urllib.parse import urlsplit
from urllib.request import url2pathname

from models.command import CommandRun, ProgramUse
from transcripts import CODEX_PREFIX, owning_session, recent_sessions, record_files

logger = logging.getLogger(__name__)

DEFAULT_HOURS: Final[int] = 24
DEFAULT_SECONDS: Final[int] = 90
DEFAULT_ROWS: Final[int] = 25
NICENESS: Final[int] = 10
WORKERS: Final[int] = 4
HEAVY_AFTER: Final[timedelta] = timedelta(seconds=30)
EXCERPT_CHARACTERS: Final[int] = 200
TIME_FORMAT: Final[str] = "%m-%d %H:%M"
CALL_MARKS: Final[tuple[bytes, ...]] = (b'"tool_use"', b'"tool_result"')
SHELL_TOOLS: Final[tuple[str, ...]] = ("Bash", "PowerShell")
CODEX_COMMAND_MARK: Final[bytes] = b'"CommandExecution"'
CUT_OFF_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^Command (?:did not complete within its \d+s timeout|timed out after \d)", re.MULTILINE
)

QUOTED_PATTERN: Final[re.Pattern[str]] = re.compile(r"""'[^']*'|"(?:[^"\\]|\\.)*\"""")
HEREDOC_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"<<-?\s*['\"]?(\w+)['\"]?([^\n]*)\n.*?^\s*\1$", re.DOTALL | re.MULTILINE
)

SEGMENT_PATTERN: Final[re.Pattern[str]] = re.compile(r"[\n;|&()]+|\$\(|\b(?:do|then|else)\b")
ASSIGNMENT_PATTERN: Final[re.Pattern[str]] = re.compile(r"^\w+=\S*$")
VARIABLE_PATTERN: Final[re.Pattern[str]] = re.compile(r"(?:^|[\s;&|(])(\w+)=([^\s;&|()$]+)")
FUNCTION_PATTERN: Final[re.Pattern[str]] = re.compile(r"(\w+)\(\)\s*\{")
EXECUTABLE_SUFFIX_PATTERN: Final[re.Pattern[str]] = re.compile(r"\.(?:exe|cmd|bat)$", re.IGNORECASE)
PROGRAM_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z_][\w.+-]+$")
LAUNCHERS: Final[frozenset[str]] = frozenset(
    {"bash", "bunx", "corepack", "env", "exec", "nice", "nohup", "npm", "npx", "pnpm", "py", "python"}
    | {"python3", "run", "sh", "sudo", "time", "timeout", "uv", "uvx", "yarn", "zsh"}
)

SUBCOMMAND_PROGRAMS: Final[frozenset[str]] = frozenset(
    {"cargo", "docker", "gh", "go", "just", "make", "xcrun"}
)

QUICK_PROGRAMS: Final[frozenset[str]] = frozenset(
    [
        "[",
        "[[",
        "awk",
        "basename",
        "break",
        "case",
        "cat",
        "cd",
        "continue",
        "cp",
        "cut",
        "date",
        "declare",
        "dirname",
        "done",
        "echo",
        "esac",
        "exit",
        "export",
        "false",
        "fi",
        "for",
        "function",
        "head",
        "if",
        "jq",
        "kill",
        "local",
        "ls",
        "mkdir",
        "mktemp",
        "mv",
        "printf",
        "ps",
        "pwd",
        "read",
        "return",
        "rm",
        "sed",
        "seq",
        "set",
        "shift",
        "sort",
        "source",
        "sysctl",
        "tail",
        "tee",
        "test",
        "touch",
        "tr",
        "true",
        "uniq",
        "unset",
        "until",
        "uptime",
        "wait",
        "wc",
        "while",
        "{",
        "}",
    ]
)


def program_names(command: str) -> set[str]:
    """Return the programs a command runs, each with its subcommand or script, leaving out quick ones."""

    names: set[str] = set()
    text = HEREDOC_PATTERN.sub(r"\2", command)
    functions = set(FUNCTION_PATTERN.findall(text))

    for name, value in VARIABLE_PATTERN.findall(text):
        text = re.sub(rf"\$(?:{name}\b|\{{{name}\}})", lambda _match, value=value: value, text)

    for segment in SEGMENT_PATTERN.split(QUOTED_PATTERN.sub(" ", text)):
        words = [
            EXECUTABLE_SUFFIX_PATTERN.sub("", word)
            for word in segment.split()
            if not ASSIGNMENT_PATTERN.match(word)
        ]

        while words and (words[0] in LAUNCHERS or words[0].startswith("-") or words[0].isdigit()):
            words = words[1:]

        if not words or words[0] in QUICK_PROGRAMS or words[0] in functions:
            continue

        path = Path(words[0])
        program = "/".join(path.parts[-2:]) if path.suffix else path.name
        rest = [word for word in words[1:] if PROGRAM_PATTERN.match(word)]

        if PROGRAM_PATTERN.match(path.name):
            names.add(" ".join([program, *rest[: 1 if program in SUBCOMMAND_PROGRAMS else 0]]))

    return names


def complete_lines(path: Path, deadline: float) -> Iterator[bytes]:
    """Yield a transcript's lines, leaving out one its session is still writing."""

    with path.open("rb") as file:
        for line in file:
            if time.monotonic() > deadline:
                raise TimeoutError

            if line.endswith(b"\n"):
                yield line


def result_text(content: object) -> str:
    """Return a tool result's text."""

    if isinstance(content, str):
        return content

    parts = content if isinstance(content, list) else []

    return " ".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))


def read_claude_runs(path: Path, since: datetime, deadline: float) -> dict[str, CommandRun]:
    """Return the shell commands a Claude Code transcript ran since a time, by the message that ran them."""

    session = owning_session(path)
    runs: dict[str, CommandRun] = {}
    messages: dict[str, str] = {}

    for line in complete_lines(path, deadline):
        if not any(mark in line for mark in CALL_MARKS):
            continue

        record = json.loads(line)
        message = record.get("message")

        if "timestamp" not in record or not isinstance(message, dict):
            continue

        at = datetime.fromisoformat(record["timestamp"])
        content = message.get("content")

        if at < since or not isinstance(content, list):
            continue

        for part in content:
            if part.get("type") == "tool_use" and str(part["name"]).endswith(SHELL_TOOLS):
                name = str(message.get("id"))
                messages[part["id"]] = name
                run = runs.setdefault(
                    name,
                    CommandRun(
                        session=session,
                        folder=str(record.get("cwd", "")),
                        started=at,
                        ended=at,
                        commands=[],
                        cut_off=False,
                    ),
                )

                run["commands"].append(str(part["input"].get("command", "")))
            elif part.get("type") == "tool_result" and part["tool_use_id"] in messages:
                run = runs[messages[part["tool_use_id"]]]
                run["ended"] = max(run["ended"], at)
                run["cut_off"] |= CUT_OFF_PATTERN.search(result_text(part.get("content"))) is not None

    return runs


def local_path(folder: str) -> str:
    """Return a folder's path on this system, given as a path or a `file:` address."""

    return url2pathname(urlsplit(folder).path) if folder.startswith("file:") else folder


def read_codex_runs(path: Path, since: datetime, deadline: float) -> dict[str, CommandRun]:
    """Return the shell commands a Codex transcript records as finished since a time, by their ID."""

    session = owning_session(path)
    runs: dict[str, CommandRun] = {}

    for line in complete_lines(path, deadline):
        if CODEX_COMMAND_MARK not in line:
            continue

        payload = json.loads(line).get("payload", {})
        item = payload.get("item", {})

        if item.get("type") != "CommandExecution" or not item.get("duration"):
            continue

        ended = datetime.fromtimestamp(payload["completed_at_ms"] / 1000, UTC)

        if ended >= since:
            took = timedelta(seconds=item["duration"]["secs"], microseconds=item["duration"]["nanos"] / 1000)

            runs[item["id"]] = CommandRun(
                session=session,
                folder=local_path(str(item["cwd"])),
                started=ended - took,
                ended=ended,
                commands=[str(item["command"][-1])],
                cut_off=False,
            )

    return runs


def read_runs(path: Path, since: datetime, deadline: float) -> dict[str, CommandRun]:
    """Return the shell commands a transcript of either harness ran since a time."""

    read = read_codex_runs if path.name.startswith(CODEX_PREFIX) else read_claude_runs

    return read(path, since, deadline)


def lower_priority() -> None:
    """Give the current process less CPU priority where the system supports it."""

    if hasattr(os, "nice"):
        os.nice(NICENESS)


def run_seconds(run: CommandRun) -> float:
    """Return how long a run took."""

    return (run["ended"] - run["started"]).total_seconds()


def summarize_programs(runs: Iterable[CommandRun]) -> list[ProgramUse]:
    """Return what each program's runs took, the most time first."""

    grouped: defaultdict[str, list[CommandRun]] = defaultdict(list)
    alone: Counter[str] = Counter()

    for run in runs:
        names = {name for command in run["commands"] for name in program_names(command)}

        for name in names:
            grouped[name].append(run)

        if len(names) == 1:
            alone[names.pop()] += round(run_seconds(run))

    uses = [
        ProgramUse(
            program=name,
            runs=len(used),
            sessions=len({run["session"] for run in used}),
            minutes=sum(map(run_seconds, used)) / 60,
            minutes_alone=alone[name] / 60,
            longest=max(map(run_seconds, used)),
            cut_off=sum(run["cut_off"] for run in used),
        )
        for name, used in grouped.items()
    ]

    return sorted(uses, key=lambda use: use["minutes"], reverse=True)


def busiest_moment(runs: Iterable[CommandRun]) -> tuple[int, datetime | None]:
    """Return the most long commands that ran at once, and when."""

    heavy = [run for run in runs if run["ended"] - run["started"] >= HEAVY_AFTER]
    changes = sorted([(run["started"], 1) for run in heavy] + [(run["ended"], -1) for run in heavy])
    running, most, moment = 0, 0, None

    for at, change in changes:
        running += change

        if running > most:
            most, moment = running, at

    return most, moment


def project_folders(project: Path) -> list[Path]:
    """Return a project's folder, with its Git worktrees when it is a repository's own folder."""

    listed = subprocess.run(
        ["git", "-C", str(project), "worktree", "list", "--porcelain"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        encoding="utf-8",
        check=False,
    ).stdout

    worktrees = [
        Path(line.removeprefix("worktree ")).resolve()
        for line in listed.splitlines()
        if line.startswith("worktree ")
    ]

    folder = project.resolve()

    return worktrees if folder in worktrees else [folder]


def excerpt(commands: str) -> str:
    """Return the start of some commands on one line."""

    return " ".join(commands.split())[:EXCERPT_CHARACTERS]


def parse_arguments() -> argparse.Namespace:
    """Return the command line's arguments."""

    parser = argparse.ArgumentParser(
        description="Show which shell commands took the most time across sessions, from their transcripts."
    )

    parser.add_argument("--session", help="read only this session and its subagents")
    parser.add_argument(
        "--project", type=Path, help="count only commands run in this project's folder and its worktrees"
    )

    parser.add_argument("--exclude", metavar="SESSION", help="leave this session and its subagents out")
    parser.add_argument(
        "--match", type=re.compile, help="count only messages whose commands match this pattern"
    )

    parser.add_argument("--hours", type=int, default=DEFAULT_HOURS, help="how far back to look")
    parser.add_argument("--seconds", type=int, default=DEFAULT_SECONDS, help="when to stop reading")
    parser.add_argument("--rows", type=int, default=DEFAULT_ROWS, help="how many rows each table shows")

    return parser.parse_args()


def main() -> None:
    """Print the programs and commands that took the most time, and how many long ones overlapped."""

    sys.stdout.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    arguments = parse_arguments()
    deadline = time.monotonic() + arguments.seconds
    since = datetime.now(UTC) - timedelta(hours=arguments.hours)
    sessions = [
        session
        for session in recent_sessions(record_files(), since, arguments.exclude)
        if arguments.session in (None, session["name"])
    ]

    paths = [path for session in sessions for path in session["files"]]
    paths = [path for path in paths if path.stat().st_mtime >= since.timestamp()]
    runs: dict[str, CommandRun] = {}
    unread = 0

    with ProcessPoolExecutor(WORKERS, initializer=lower_priority) as pool:
        for future in [pool.submit(partial(read_runs, path, since, deadline)) for path in paths]:
            try:
                # A resumed or forked session's transcript repeats the messages of the one it came from.
                runs = {**future.result(), **runs}
            except (TimeoutError, FileNotFoundError):
                unread += 1

    write = sys.stdout.write
    found = [
        run
        for run in runs.values()
        if arguments.match is None or any(map(arguments.match.search, run["commands"]))
    ]

    if arguments.project is not None:
        folders = project_folders(arguments.project)
        found = [run for run in found if any(map(Path(run["folder"]).resolve().is_relative_to, folders))]

    most, moment = busiest_moment(found)

    write("program\truns\tsessions\tminutes\tminutes alone\tlongest seconds\tcut off\n")

    for use in summarize_programs(found)[: arguments.rows]:
        write(
            f"{use['program']}\t{use['runs']}\t{use['sessions']}\t{use['minutes']:.0f}\t{use['minutes_alone']:.0f}"
            f"\t{use['longest']:.0f}\t{use['cut_off']}\n"
        )

    write("\nseconds\tcut off\tstarted\tsession\tfolder\tprograms\tcommands\n")

    for run in sorted(found, key=run_seconds, reverse=True)[: arguments.rows]:
        programs = {name for command in run["commands"] for name in program_names(command)}

        write(
            f"{run_seconds(run):.0f}\t{'yes' if run['cut_off'] else 'no'}"
            f"\t{run['started'].astimezone().strftime(TIME_FORMAT)}\t{run['session']}\t{run['folder']}"
            f"\t{', '.join(sorted(programs))}\t{excerpt(' '.join(run['commands']))}\n"
        )

    if moment is not None:
        write(
            f"\nMost commands over {HEAVY_AFTER.seconds} seconds at once: {most}, at {moment.astimezone().strftime(TIME_FORMAT)}\n"
        )

    logger.info(
        "Read %s of %s transcripts: %s messages with commands in %s sessions, %.0f minutes",
        len(paths) - unread,
        len(paths),
        len(found),
        len({run["session"] for run in found}),
        sum(run_seconds(run) for run in found) / 60,
    )


if __name__ == "__main__":
    main()
