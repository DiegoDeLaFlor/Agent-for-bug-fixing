from __future__ import annotations

import pytest

from agent_framework.agents.programmer import ProgrammerAgent
from agent_framework.state import RCAReport, WorkflowState


@pytest.mark.asyncio
async def test_programmer_builds_patch_plan(tmp_path):
    state = WorkflowState(ticket_path="ticket.json", workspace_path=str(tmp_path))
    state.ticket_input = {"ticket_id": "BUG-2"}
    state.rca_report = RCAReport(
        symptom="x",
        probable_cause="y",
        suspected_files=["module/a.py"],
        impact_assessment="z",
    )

    updated = await ProgrammerAgent().run(state)

    assert "BUG-2" in updated.proposed_patch.summary
    assert updated.proposed_patch.change_plan
    assert "module/a.py" in updated.proposed_patch.change_plan[0]
