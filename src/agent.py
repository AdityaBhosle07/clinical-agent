"""Main orchestrator — runs the full pre-visit intake workflow."""
import uuid, logging
from src.memory import SessionMemory
from src.reasoning import (
    lookup_patient_data, classify_symptoms, check_escalation,
    ask_clarification, generate_intake_summary
)
from src.audit_logger import audit_logger
from src.compliance import anonymize_patient_id

logger = logging.getLogger("ClinicalAgent.Agent")
MAX_CLARIFICATION_ROUNDS = 2

def simulate_patient_response(question: str, patient_data: dict) -> str:
    complaint = patient_data.get("chief_complaint", "").lower()
    vitals = patient_data.get("vitals", {})
    if any(t in complaint for t in ["chest pain", "chest tightness"]):
        return f"The pain is in the center of my chest, started about 2 hours ago. It's a 7 out of 10. I also feel sweaty."
    if "shortness of breath" in complaint or "difficulty breathing" in complaint:
        return f"I can't breathe well when lying down. It started a week ago and is getting worse. Maybe a 6 out of 10."
    if "headache" in complaint or "vision" in complaint:
        return f"Sharp pain behind my eyes, started suddenly about an hour ago. My vision is blurry. I'd say 8 out of 10."
    if any(t in complaint for t in ["feeling off", "not feeling great", "some pain", "something with my stomach"]):
        return f"It started about 3 days ago. I have some pain in my abdomen, around a 4 out of 10. No nausea or vomiting."
    return f"I've had these symptoms for about 2 days. The discomfort is around a 4 out of 10."

def run_intake(patient_id: str) -> dict:
    session_id = str(uuid.uuid4())[:8]
    anon = anonymize_patient_id(patient_id)
    memory = SessionMemory(session_id=session_id, patient_id=patient_id)

    audit_logger.log("SESSION_START", anon, session_id, {"patient_id": patient_id})

    # Mode 1: Lookup
    memory = lookup_patient_data(patient_id, memory)

    # Mode 2: Pattern Recognition — classify
    memory = classify_symptoms(memory)

    # Mode 2: Pattern Recognition — escalation check
    memory = check_escalation(memory)

    if memory.final_outcome == "escalate":
        memory = generate_intake_summary(memory)
        audit_logger.log("SESSION_END", anon, session_id, {"outcome": "escalate", "reason": memory.escalation_reason})
        return _build_result(memory)

    # Mode 3: Exploration — clarify if vague
    while memory.complaint_specificity < 0.6 and memory.clarification_rounds < MAX_CLARIFICATION_ROUNDS:
        memory, question = ask_clarification(memory)
        response = simulate_patient_response(question, memory.patient_data)
        memory.clarification_responses.append(response)
        memory.patient_data["chief_complaint"] += f" [Clarification: {response}]"
        memory.complaint_specificity = min(memory.complaint_specificity + 0.35, 0.95)
        memory = classify_symptoms(memory)
        memory = check_escalation(memory)
        if memory.final_outcome == "escalate":
            break

    if not memory.final_outcome:
        memory.final_outcome = "clarify" if memory.clarification_rounds > 0 else "complete"

    memory = generate_intake_summary(memory)
    audit_logger.log("SESSION_END", anon, session_id, {"outcome": memory.final_outcome})
    return _build_result(memory)

def _build_result(memory: SessionMemory) -> dict:
    return {
        "patient_id": memory.patient_id,
        "session_id": memory.session_id,
        "final_outcome": memory.final_outcome,
        "severity_score": memory.severity_score,
        "red_flags": memory.red_flags,
        "symptoms": memory.symptoms,
        "classification": memory.classification,
        "escalation_reason": memory.escalation_reason,
        "clarification_rounds": memory.clarification_rounds,
        "drug_interactions": len(memory.drug_interactions),
        "allergy_conflicts": len(memory.allergy_conflicts),
        "reasoning_steps": len(memory.reasoning_steps),
        "reasoning_modes": list(dict.fromkeys(s.mode for s in memory.reasoning_steps)),
        "intake_note": memory.intake_note,
        "physician_alerts": memory.physician_alerts,
    }
