"""Session memory — tracks full state and reasoning chain for one patient session."""
from dataclasses import dataclass, field
from typing import Any

@dataclass
class ReasoningStep:
    step_name: str
    mode: str
    input_data: dict[str, Any]
    output_data: dict[str, Any]
    confidence: float
    notes: str = ""

@dataclass
class SessionMemory:
    session_id: str
    patient_id: str
    patient_data: dict[str, Any] = field(default_factory=dict)
    reasoning_steps: list[ReasoningStep] = field(default_factory=list)
    clarification_rounds: int = 0
    clarifications_asked: list[str] = field(default_factory=list)
    clarification_responses: list[str] = field(default_factory=list)
    final_outcome: str = ""
    escalation_reason: str = ""
    intake_note: str = ""
    physician_alerts: list[str] = field(default_factory=list)
    drug_interactions: list[dict] = field(default_factory=list)
    allergy_conflicts: list[dict] = field(default_factory=list)
    symptoms: list[str] = field(default_factory=list)
    severity_score: int = 0
    red_flags: list[str] = field(default_factory=list)
    classification: str = ""
    complaint_specificity: float = 1.0

    def add_step(self, step: ReasoningStep) -> None:
        self.reasoning_steps.append(step)
