from pathlib import Path

from hallu_bench_ams.utils.trajectory import build_trajectory


def test_build_trajectory_from_codex_log():
    log_path = Path(__file__).parent / "data" / "agent.log"
    events = build_trajectory(log_path)

    assert [event["type"] for event in events] == [
        "prompt",
        "response",
        "command",
        "response",
        "command",
        "response",
    ]
    assert events[0] == {
        "type": "prompt",
        "role": "user",
        "content": "Measure the AC response.",
    }
    assert events[1] == {
        "type": "response",
        "role": "assistant",
        "content": "I will inspect the netlist first.",
    }
    assert events[2] == {
        "type": "command",
        "tool": "exec",
        "command": "/bin/bash -lc 'echo hello'",
        "stdout": "hello",
        "stderr": "",
        "exit_code": 0,
    }
    assert events[4] == {
        "type": "command",
        "tool": "apply_patch",
        "command": "apply patch",
        "stdout": "patch: completed\n/app/output.json",
        "stderr": "",
        "exit_code": 0,
    }
