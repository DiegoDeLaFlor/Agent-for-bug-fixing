from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class VerificationStatus(str, Enum):
    PENDING = "PENDING"
    PASS = "PASS"
    FAIL = "FAIL"
    FAILED_NEEDS_HUMAN = "FAILED_NEEDS_HUMAN"


@dataclass(slots=True)
class RCAReport:
    symptom: str = ""
    probable_cause: str = ""
    suspected_files: list[str] = field(default_factory=list)
    impact_assessment: str = ""


@dataclass(slots=True)
class PatchProposal:
    summary: str = ""
    change_plan: list[str] = field(default_factory=list)
    risk_notes: str = ""


@dataclass(slots=True)
class ExecutionResult:
    command: str = ""
    exit_code: int = 0
    stdout: str = ""
    stderr: str = ""


@dataclass(slots=True)
class WorkflowState:
    ticket_path: str
    workspace_path: str
    ticket_input: dict[str, Any] = field(default_factory=dict)
    rca_report: RCAReport = field(default_factory=RCAReport)
    proposed_patch: PatchProposal = field(default_factory=PatchProposal)
    test_results: ExecutionResult = field(default_factory=ExecutionResult)
    verification_status: VerificationStatus = VerificationStatus.PENDING
    retry_count: int = 0
    max_retries: int = 2
    error_log: list[str] = field(default_factory=list)

    def can_retry(self) -> bool:
        return self.retry_count < self.max_retries

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["verification_status"] = self.verification_status.value
        return payload

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "WorkflowState":
        status = VerificationStatus(payload.get("verification_status", VerificationStatus.PENDING.value))

        rca = payload.get("rca_report", {})
        patch = payload.get("proposed_patch", {})
        test = payload.get("test_results", {})

        return cls(
            ticket_path=payload["ticket_path"],
            workspace_path=payload["workspace_path"],
            ticket_input=payload.get("ticket_input", {}),
            rca_report=RCAReport(**rca),
            proposed_patch=PatchProposal(**patch),
            test_results=ExecutionResult(**test),
            verification_status=status,
            retry_count=int(payload.get("retry_count", 0)),
            max_retries=int(payload.get("max_retries", 2)),
            error_log=list(payload.get("error_log", [])),
        )
