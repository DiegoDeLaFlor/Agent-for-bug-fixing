from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from agent_framework.state import VerificationStatus, WorkflowState

AgentCallable = Callable[[WorkflowState], Awaitable[WorkflowState]]


class WorkflowOrchestrator:
    """Coordinates Researcher -> Programmer -> Verifier with QA retry loop."""

    def __init__(
        self,
        researcher: AgentCallable,
        programmer: AgentCallable,
        verifier: AgentCallable,
        max_retries: int = 2,
    ) -> None:
        self.researcher = researcher
        self.programmer = programmer
        self.verifier = verifier
        self.max_retries = max_retries

    async def run(self, state: WorkflowState, use_langgraph: bool = True) -> WorkflowState:
        state.max_retries = self.max_retries

        if use_langgraph:
            try:
                graph_app = self.build_langgraph_app()
                result = await graph_app.ainvoke(state.to_dict())
                return WorkflowState.from_dict(result)
            except ModuleNotFoundError:
                state.error_log.append("LangGraph is not installed. Falling back to manual execution.")

        return await self._run_manually(state)

    async def _run_manually(self, state: WorkflowState) -> WorkflowState:
        state = await self.researcher(state)

        while True:
            state = await self.programmer(state)
            state = await self.verifier(state)

            if state.verification_status == VerificationStatus.PASS:
                return state

            if state.verification_status != VerificationStatus.FAIL:
                return state

            if state.can_retry():
                state.retry_count += 1
                continue

            state.verification_status = VerificationStatus.FAILED_NEEDS_HUMAN
            state.error_log.append("Retry budget exhausted. Manual intervention required.")
            return state

    def build_langgraph_app(self) -> Any:
        from langgraph.graph import END, StateGraph

        graph = StateGraph(dict)

        async def researcher_node(payload: dict[str, Any]) -> dict[str, Any]:
            state = WorkflowState.from_dict(payload)
            state = await self.researcher(state)
            return state.to_dict()

        async def programmer_node(payload: dict[str, Any]) -> dict[str, Any]:
            state = WorkflowState.from_dict(payload)
            state = await self.programmer(state)
            return state.to_dict()

        async def verifier_node(payload: dict[str, Any]) -> dict[str, Any]:
            state = WorkflowState.from_dict(payload)
            state = await self.verifier(state)

            if state.verification_status == VerificationStatus.FAIL and state.can_retry():
                state.retry_count += 1
            elif state.verification_status == VerificationStatus.FAIL and not state.can_retry():
                state.verification_status = VerificationStatus.FAILED_NEEDS_HUMAN
                state.error_log.append("Retry budget exhausted. Manual intervention required.")

            return state.to_dict()

        def route_after_verifier(payload: dict[str, Any]) -> str:
            status = payload.get("verification_status", VerificationStatus.PENDING.value)
            if status == VerificationStatus.PASS.value:
                return "end"
            if status == VerificationStatus.FAIL.value:
                return "programmer"
            return "end"

        graph.add_node("researcher", researcher_node)
        graph.add_node("programmer", programmer_node)
        graph.add_node("verifier", verifier_node)

        graph.set_entry_point("researcher")
        graph.add_edge("researcher", "programmer")
        graph.add_edge("programmer", "verifier")
        graph.add_conditional_edges(
            "verifier",
            route_after_verifier,
            {
                "programmer": "programmer",
                "end": END,
            },
        )

        return graph.compile()
