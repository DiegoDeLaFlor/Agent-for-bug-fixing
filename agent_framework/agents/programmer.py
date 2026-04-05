from __future__ import annotations

from agent_framework.state import WorkflowState


class ProgrammerAgent:
    """Produces a minimal senior-level fix proposal from RCA evidence."""

    async def run(self, state: WorkflowState) -> WorkflowState:
        ticket_id = state.ticket_input.get("ticket_id", "UNKNOWN")

        suspected_files = state.rca_report.suspected_files
        if suspected_files:
            primary_target = suspected_files[0]
        else:
            primary_target = "No concrete file detected; requires deeper repository context"

        state.proposed_patch.summary = (
            f"[{ticket_id}] Adjust processing sequence to align actual behavior with expected behavior."
        )
        state.proposed_patch.change_plan = [
            f"Inspect and update logic in: {primary_target}",
            "Introduce or update a regression test that reproduces the bug before the fix.",
            "Validate side effects on related modules and downstream consumers.",
        ]

        if state.error_log:
            state.proposed_patch.risk_notes = (
                "Verifier reported failures in previous attempt. Focus on deterministic test setup and "
                "edge-case coverage before next retry."
            )
        else:
            state.proposed_patch.risk_notes = (
                "Primary risk is regression in adjacent calculation paths; include focused integration checks."
            )

        return state
