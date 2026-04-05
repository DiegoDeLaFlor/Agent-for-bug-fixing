from __future__ import annotations

from agent_framework.state import VerificationStatus, WorkflowState
from agent_framework.tools.test_runner import run_test_target


class VerifierAgent:
    """Runs QA validation and decides PASS/FAIL for the proposed fix."""

    async def run(self, state: WorkflowState) -> WorkflowState:
        target = state.ticket_input.get("test_target", "tests")
        result = await run_test_target(state.workspace_path, target=target)
        state.test_results = result

        if result.exit_code == 0:
            state.verification_status = VerificationStatus.PASS
            return state

        state.verification_status = VerificationStatus.FAIL
        state.error_log.append(
            "Verifier failed test target. Review test output and adjust implementation strategy."
        )
        if result.stderr.strip():
            state.error_log.append(result.stderr.strip())
        elif result.stdout.strip():
            state.error_log.append(result.stdout.strip())

        return state
