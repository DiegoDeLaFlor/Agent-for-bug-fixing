from __future__ import annotations

import pytest

from agent_framework.orchestrator import WorkflowOrchestrator
from agent_framework.state import VerificationStatus, WorkflowState


@pytest.mark.asyncio
async def test_orchestrator_retries_then_passes(tmp_path):
    calls = {"verifier": 0}

    async def researcher(state: WorkflowState) -> WorkflowState:
        state.ticket_input = {"ticket_id": "BUG-1"}
        return state

    async def programmer(state: WorkflowState) -> WorkflowState:
        state.proposed_patch.summary = "fix"
        return state

    async def verifier(state: WorkflowState) -> WorkflowState:
        calls["verifier"] += 1
        if calls["verifier"] == 1:
            state.verification_status = VerificationStatus.FAIL
            state.error_log.append("first attempt failed")
        else:
            state.verification_status = VerificationStatus.PASS
        return state

    orchestrator = WorkflowOrchestrator(researcher, programmer, verifier, max_retries=2)
    initial = WorkflowState(ticket_path="ticket.json", workspace_path=str(tmp_path))

    final = await orchestrator.run(initial, use_langgraph=False)

    assert final.verification_status == VerificationStatus.PASS
    assert final.retry_count == 1
    assert calls["verifier"] == 2


@pytest.mark.asyncio
async def test_orchestrator_stops_after_retry_budget(tmp_path):
    async def researcher(state: WorkflowState) -> WorkflowState:
        return state

    async def programmer(state: WorkflowState) -> WorkflowState:
        return state

    async def verifier(state: WorkflowState) -> WorkflowState:
        state.verification_status = VerificationStatus.FAIL
        state.error_log.append("still failing")
        return state

    orchestrator = WorkflowOrchestrator(researcher, programmer, verifier, max_retries=1)
    initial = WorkflowState(ticket_path="ticket.json", workspace_path=str(tmp_path), max_retries=1)

    final = await orchestrator.run(initial, use_langgraph=False)

    assert final.verification_status == VerificationStatus.FAILED_NEEDS_HUMAN
    assert final.retry_count == 1
    assert any("Retry budget exhausted" in entry for entry in final.error_log)
