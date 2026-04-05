from __future__ import annotations

import json

import pytest

from agent_framework.agents.researcher import ResearcherAgent
from agent_framework.state import WorkflowState


@pytest.mark.asyncio
async def test_researcher_populates_rca(tmp_path):
    ticket_path = tmp_path / "ticket.json"
    ticket_path.write_text(
        json.dumps(
            {
                "ticket_id": "BUG-1",
                "title": "Wrong order",
                "expected_behavior": "A then B",
                "actual_behavior": "B then A",
                "search_terms": ["order"],
                "test_target": "tests",
            }
        ),
        encoding="utf-8",
    )

    source_file = tmp_path / "service.py"
    source_file.write_text("def order_logic():\n    return 'broken'\n", encoding="utf-8")

    state = WorkflowState(ticket_path=str(ticket_path), workspace_path=str(tmp_path))
    updated = await ResearcherAgent().run(state)

    assert "Wrong order" in updated.rca_report.symptom
    assert updated.rca_report.suspected_files
    assert updated.ticket_input["ticket_id"] == "BUG-1"
