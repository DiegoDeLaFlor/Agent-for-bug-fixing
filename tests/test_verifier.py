from __future__ import annotations

from types import SimpleNamespace

import pytest

from agent_framework.agents.verifier import VerifierAgent
from agent_framework.state import VerificationStatus, WorkflowState


@pytest.mark.asyncio
async def test_verifier_sets_fail_on_nonzero_exit(monkeypatch, tmp_path):
    async def fake_run_test_target(workspace_path: str, target: str = "tests"):
        _ = (workspace_path, target)
        return SimpleNamespace(command="pytest -q tests", exit_code=1, stdout="boom", stderr="")

    monkeypatch.setattr("agent_framework.agents.verifier.run_test_target", fake_run_test_target)

    state = WorkflowState(ticket_path="ticket.json", workspace_path=str(tmp_path))
    state.ticket_input = {"test_target": "tests"}

    updated = await VerifierAgent().run(state)

    assert updated.verification_status == VerificationStatus.FAIL
    assert updated.error_log


@pytest.mark.asyncio
async def test_verifier_sets_pass_on_zero_exit(monkeypatch, tmp_path):
    async def fake_run_test_target(workspace_path: str, target: str = "tests"):
        _ = (workspace_path, target)
        return SimpleNamespace(command="pytest -q tests", exit_code=0, stdout="ok", stderr="")

    monkeypatch.setattr("agent_framework.agents.verifier.run_test_target", fake_run_test_target)

    state = WorkflowState(ticket_path="ticket.json", workspace_path=str(tmp_path))
    state.ticket_input = {"test_target": "tests"}

    updated = await VerifierAgent().run(state)

    assert updated.verification_status == VerificationStatus.PASS
