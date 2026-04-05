from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from agent_framework.state import ExecutionResult


async def run_test_target(workspace_path: str, target: str = "tests") -> ExecutionResult:
    workspace = Path(workspace_path)
    command = [sys.executable, "-m", "pytest", "-q", target]

    result = subprocess.run(
        command,
        cwd=workspace,
        check=False,
        capture_output=True,
        text=True,
    )

    return ExecutionResult(
        command=" ".join(command),
        exit_code=result.returncode,
        stdout=result.stdout,
        stderr=result.stderr,
    )
