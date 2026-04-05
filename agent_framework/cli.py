from __future__ import annotations

import argparse
import asyncio
import json
from typing import Any

from agent_framework.agents.programmer import ProgrammerAgent
from agent_framework.agents.researcher import ResearcherAgent
from agent_framework.agents.verifier import VerifierAgent
from agent_framework.orchestrator import WorkflowOrchestrator
from agent_framework.state import WorkflowState


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run bug-fixing multi-agent workflow")
    parser.add_argument("--ticket", required=True, help="Path to ticket JSON")
    parser.add_argument("--workspace", required=True, help="Path to workspace repository")
    parser.add_argument("--max-retries", type=int, default=2, help="Retry budget after verifier fail")
    parser.add_argument(
        "--no-langgraph",
        action="store_true",
        help="Disable LangGraph execution and force manual orchestration",
    )
    return parser.parse_args()


def _to_summary(state: WorkflowState) -> dict[str, Any]:
    return {
        "verification_status": state.verification_status.value,
        "retry_count": state.retry_count,
        "rca_report": {
            "symptom": state.rca_report.symptom,
            "probable_cause": state.rca_report.probable_cause,
            "suspected_files": state.rca_report.suspected_files,
            "impact_assessment": state.rca_report.impact_assessment,
        },
        "proposed_patch": {
            "summary": state.proposed_patch.summary,
            "change_plan": state.proposed_patch.change_plan,
            "risk_notes": state.proposed_patch.risk_notes,
        },
        "test_results": {
            "command": state.test_results.command,
            "exit_code": state.test_results.exit_code,
            "stdout": state.test_results.stdout,
            "stderr": state.test_results.stderr,
        },
        "error_log": state.error_log,
    }


async def _run() -> int:
    args = _parse_args()

    researcher = ResearcherAgent()
    programmer = ProgrammerAgent()
    verifier = VerifierAgent()

    orchestrator = WorkflowOrchestrator(
        researcher=researcher.run,
        programmer=programmer.run,
        verifier=verifier.run,
        max_retries=args.max_retries,
    )

    initial_state = WorkflowState(
        ticket_path=args.ticket,
        workspace_path=args.workspace,
        max_retries=args.max_retries,
    )

    final_state = await orchestrator.run(initial_state, use_langgraph=not args.no_langgraph)
    print(json.dumps(_to_summary(final_state), indent=2))

    return 0 if final_state.verification_status.value == "PASS" else 1


def main() -> None:
    raise SystemExit(asyncio.run(_run()))


if __name__ == "__main__":
    main()
