"""Helpers for exporting passive run trajectories.

The exporter only reads already-written run artifacts and never mutates the harness
or agent execution flow.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
EXEC_SUCCESS_RE = re.compile(r"^succeeded in .*:$")
EXEC_FAILURE_RE = re.compile(r"^failed in .*:$")
TRANSCRIPT_LABELS = {"user", "codex", "exec", "apply patch", "tokens used"}


def _strip_ansi(text: str) -> str:
    return ANSI_ESCAPE_RE.sub("", text)


def _normalize_lines(text: str) -> list[str]:
    normalized = _strip_ansi(text).replace("\r\n", "\n").replace("\r", "\n")
    return normalized.split("\n")


def _find_transcript_start(lines: list[str]) -> int:
    separators = [idx for idx, line in enumerate(lines) if line.strip() == "--------"]
    if len(separators) >= 2:
        return separators[1] + 1
    return 0


def _join_block(lines: list[str]) -> str:
    return "\n".join(lines).strip("\n")


def _parse_exec_block(lines: list[str]) -> dict[str, Any]:
    command = lines[0].strip() if lines else ""
    payload_lines = lines[1:] if len(lines) > 1 else []
    exit_code = 0

    if payload_lines:
        status_line = payload_lines[0].strip()
        if EXEC_SUCCESS_RE.match(status_line):
            payload_lines = payload_lines[1:]
        elif EXEC_FAILURE_RE.match(status_line):
            payload_lines = payload_lines[1:]
            exit_code = 1

    payload = _join_block(payload_lines)
    event: dict[str, Any] = {
        "type": "command",
        "tool": "exec",
        "command": command,
        "stdout": "",
        "stderr": "",
        "exit_code": exit_code,
    }

    if exit_code == 0:
        event["stdout"] = payload
    else:
        event["stderr"] = payload

    return event


def _parse_tool_block(tool: str, lines: list[str]) -> dict[str, Any]:
    return {
        "type": "command",
        "tool": tool.replace(" ", "_"),
        "command": tool,
        "stdout": _join_block(lines),
        "stderr": "",
        "exit_code": 0,
    }


def build_trajectory(agent_log_path: Path) -> list[dict[str, Any]]:
    """Build a trajectory from a Codex CLI transcript.

    Args:
        agent_log_path: Path to the agent log written by the Codex CLI session.

    Returns:
        A list of event dictionaries in chronological order.
    """
    lines = _normalize_lines(agent_log_path.read_text())
    start_idx = _find_transcript_start(lines)
    events: list[dict[str, Any]] = []
    idx = start_idx

    while idx < len(lines):
        label = lines[idx].strip()
        if not label:
            idx += 1
            continue

        if label == "tokens used":
            break

        if label not in TRANSCRIPT_LABELS:
            idx += 1
            continue

        idx += 1
        block: list[str] = []
        while idx < len(lines) and lines[idx].strip() not in TRANSCRIPT_LABELS:
            block.append(lines[idx])
            idx += 1

        if label == "user":
            events.append({"type": "prompt", "role": "user", "content": _join_block(block)})
        elif label == "codex":
            events.append(
                {"type": "response", "role": "assistant", "content": _join_block(block)}
            )
        elif label == "exec":
            events.append(_parse_exec_block(block))
        else:
            events.append(_parse_tool_block(label, block))

    return events


def write_trajectory_json(trial_output_path: Path) -> Path | None:
    """Write ``trajectory.json`` for a completed trial if a transcript exists."""
    agent_log_path = trial_output_path / "sessions" / "agent.log"
    if not agent_log_path.exists():
        return None

    trajectory = build_trajectory(agent_log_path)
    trajectory_path = trial_output_path / "trajectory.json"
    trajectory_path.write_text(json.dumps(trajectory, indent=2))
    return trajectory_path
