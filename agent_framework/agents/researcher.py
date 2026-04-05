from __future__ import annotations

from agent_framework.state import WorkflowState
from agent_framework.tools.codebase_scanner import find_suspected_files
from agent_framework.tools.ticket_reader import read_ticket


class ResearcherAgent:
    """Generates a structured RCA report from ticket data and codebase signals."""

    async def run(self, state: WorkflowState) -> WorkflowState:
        ticket = read_ticket(state.ticket_path)
        state.ticket_input = ticket

        search_terms = ticket.get("search_terms", [])
        suspected_files = find_suspected_files(state.workspace_path, search_terms=search_terms)

        state.rca_report.symptom = (
            f"{ticket['title']}: expected '{ticket['expected_behavior']}' "
            f"but observed '{ticket['actual_behavior']}'."
        )
        state.rca_report.probable_cause = (
            "Potential logic ordering or transformation issue around the identified search terms."
        )
        state.rca_report.suspected_files = suspected_files
        state.rca_report.impact_assessment = (
            "Risk of behavioral regression in dependent calculation or display flows."
        )

        return state
