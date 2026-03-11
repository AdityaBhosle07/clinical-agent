"""LLM reasoning engine — Lookup, Pattern Recognition, Exploration modes."""
import json, logging, os, time, re
from typing import Any

try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    genai = None
    GENAI_AVAILABLE = False

from src.prompts import CLASSIFY_SYMPTOMS_V1, ESCALATION_CHECK_V1, CLARIFICATION_V1, INTAKE_SUMMARY_V1
from src.memory import SessionMemory, ReasoningStep
from src.mock_api import fetch_patient, check_drug_interactions, check_allergy_conflicts
from src.audit_logger import audit_logger
from src.compliance import anonymize_patient_id

logger = logging.getLogger("ClinicalAgent.Reasoning")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
if GENAI_AVAILABLE and GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-1.5-flash")
else:
    model = None
    logger.warning("Running in MOCK mode")

def _call_llm(prompt: str, retries: int = 3) -> str:
    if not model:
        return _mock_llm(prompt)
    for attempt in range(retries):
        try:
            r = model.generate_content(prompt, generation_config=genai.GenerationConfig(temperature=0.2, max_output_tokens=512))
            return r.text
        except Exception as e:
            if attempt == retries - 1: raise
            time.sleep(1.0 * (2 ** attempt))
    return ""

def _parse_json(raw: str) -> dict[str, Any]:
    clean = re.sub(r"```json|```", "", raw).strip()
    try: return json.loads(clean)
    except: return {}

def _mock_llm(prompt: str) -> str:
    p = prompt.lower()
    if "classify the situation" in p:
        vague = any(t in p for t in ["feeling off", "not feeling great", "some pain", "something with my stomach"])
        if vague:
            return json.dumps({"symptoms": ["general_complaint"], "severity_score": 3, "red_flags": [], "complaint_specificity": 0.3, "classification": "unclear", "reasoning": "Vague complaint"})
        severity, flags, cls = 3, [], "general"
        for term, s, c in [("chest pain",8,"cardiac"),("chest tightness",8,"cardiac"),("shortness of breath",8,"respiratory"),("difficulty breathing",8,"respiratory"),("confusion",8,"neurological"),("arm weakness",8,"neurological"),("vision changes",8,"neurological"),("severe headache",8,"neurological"),("sweating",7,"cardiac")]:
            if term in p: severity=max(severity,s); flags.append(term); cls=c; break
        for term in ["sore throat","runny nose","annual checkup","ear infection","feeling much better","sprained ankle","lower back pain","cough","follow-up"]:
            if term in p: severity=min(severity,4); cls="general"; break
        spo2 = re.search(r'spo2\s*(\d+)%', p)
        if spo2 and int(spo2.group(1)) < 94: severity=max(severity,7); flags.append("low_spo2")
        return json.dumps({"symptoms": flags or ["general_complaint"], "severity_score": severity, "red_flags": flags, "complaint_specificity": 0.85, "classification": cls, "reasoning": "Mock classification"})
    elif "determine if immediate escalation" in p:
        sev = re.search(r'severity score:\s*(\d+)/10', p)
        spo2 = re.search(r'spo2\s*(\d+)%', p)
        bp = re.search(r'bp\s*([\d]+)/([\d]+)', p)
        hr = re.search(r'hr\s*(\d+)', p)
        sev_val = int(sev.group(1)) if sev else 0
        spo2_val = int(spo2.group(1)) if spo2 else 100
        systolic = int(bp.group(1)) if bp else 120
        hr_val = int(hr.group(1)) if hr else 70
        escalate = sev_val >= 7 or spo2_val < 94 or systolic > 180 or systolic < 90 or hr_val > 120 or hr_val < 50
        reason = None
        if sev_val >= 7: reason = f"Severity score {sev_val}/10 meets escalation threshold"
        elif spo2_val < 94: reason = f"SpO2 {spo2_val}% below safe threshold"
        elif systolic > 180: reason = f"Systolic BP {systolic} critically elevated"
        elif hr_val > 120: reason = f"Heart rate {hr_val} critically elevated"
        return json.dumps({"should_escalate": bool(escalate), "escalation_reason": reason, "urgency_level": "immediate" if escalate else "routine", "recommended_action": "Alert physician immediately" if escalate else "Standard intake"})
    elif "clarifying question" in p:
        return json.dumps({"clarifying_question": "Can you describe your symptoms in more detail — where you feel discomfort, when it started, and how severe it is on a scale of 1 to 10?", "information_sought": "Location, onset, severity", "priority": "pain_location"})
    elif "soap-style" in p:
        return json.dumps({"intake_note": "Patient presents with chief complaint requiring clinical evaluation. Vitals reviewed and documented. Pre-visit intake complete.", "priority_flag": "routine", "physician_alerts": []})
    return json.dumps({})

# ── Mode 1: Lookup ─────────────────────────────────────────────────────────────
def lookup_patient_data(patient_id: str, memory: SessionMemory) -> SessionMemory:
    anon = anonymize_patient_id(patient_id)
    patient = fetch_patient(patient_id)
    memory.patient_data = patient
    memory.drug_interactions = check_drug_interactions(patient.get("medications", []))
    memory.allergy_conflicts = check_allergy_conflicts(patient.get("medications", []), patient.get("allergies", []))
    memory.add_step(ReasoningStep("lookup_patient", "lookup", {"patient_id": patient_id}, {"drug_interactions": len(memory.drug_interactions), "allergy_conflicts": len(memory.allergy_conflicts)}, 1.0))
    audit_logger.log("LOOKUP_COMPLETE", anon, memory.session_id, {"drug_interactions": len(memory.drug_interactions)}, "lookup")
    return memory

# ── Mode 2: Pattern Recognition ────────────────────────────────────────────────
def classify_symptoms(memory: SessionMemory) -> SessionMemory:
    p = memory.patient_data
    v = p.get("vitals", {})
    prompt = CLASSIFY_SYMPTOMS_V1.format(age=p.get("age"), chief_complaint=p.get("chief_complaint"), bp=v.get("bp"), hr=v.get("hr"), temp=v.get("temp"), spo2=v.get("spo2"), medications=", ".join(p.get("medications", [])) or "none", allergies=", ".join(p.get("allergies", [])) or "none")
    result = _parse_json(_call_llm(prompt))
    memory.symptoms = result.get("symptoms", [])
    memory.severity_score = result.get("severity_score", 1)
    memory.red_flags = result.get("red_flags", [])
    memory.classification = result.get("classification", "unclear")
    memory.complaint_specificity = result.get("complaint_specificity", 1.0)
    if memory.allergy_conflicts: memory.severity_score = max(memory.severity_score, 6); memory.red_flags.append("allergy_conflict")
    if any("HIGH" in i.get("interaction","") for i in memory.drug_interactions): memory.red_flags.append("high_risk_drug_interaction")
    memory.add_step(ReasoningStep("classify_symptoms", "pattern_recognition", {"complaint": p.get("chief_complaint")}, result, memory.complaint_specificity))
    audit_logger.log("CLASSIFICATION_COMPLETE", anonymize_patient_id(memory.patient_id), memory.session_id, {"severity": memory.severity_score, "flags": memory.red_flags}, "pattern_recognition")
    return memory

def check_escalation(memory: SessionMemory) -> SessionMemory:
    p = memory.patient_data
    v = p.get("vitals", {})
    prompt = ESCALATION_CHECK_V1.format(symptoms=memory.symptoms, severity_score=memory.severity_score, red_flags=memory.red_flags, classification=memory.classification, bp=v.get("bp"), hr=v.get("hr"), spo2=v.get("spo2"), age=p.get("age"), medications=", ".join(p.get("medications", [])) or "none")
    result = _parse_json(_call_llm(prompt))
    if result.get("should_escalate"):
        memory.final_outcome = "escalate"
        memory.escalation_reason = result.get("escalation_reason", "")
    memory.add_step(ReasoningStep("check_escalation", "pattern_recognition", {"severity": memory.severity_score}, result, 0.95))
    audit_logger.log("ESCALATION_CHECK", anonymize_patient_id(memory.patient_id), memory.session_id, result, "pattern_recognition")
    return memory

# ── Mode 3: Exploration ─────────────────────────────────────────────────────────
def ask_clarification(memory: SessionMemory) -> tuple[SessionMemory, str]:
    unclear = []
    if memory.complaint_specificity < 0.5: unclear.append("location of discomfort")
    if not memory.symptoms or memory.symptoms == ["general_complaint"]: unclear.append("specific symptoms")
    if memory.classification == "unclear": unclear.append("onset and character")
    prompt = CLARIFICATION_V1.format(chief_complaint=memory.patient_data.get("chief_complaint"), confidence=memory.complaint_specificity, unclear_aspects=", ".join(unclear) or "general specificity")
    result = _parse_json(_call_llm(prompt))
    question = result.get("clarifying_question", "Can you describe your symptoms in more detail?")
    memory.clarification_rounds += 1
    memory.clarifications_asked.append(question)
    memory.add_step(ReasoningStep("ask_clarification", "exploration", {"specificity": memory.complaint_specificity}, result, 0.8, f"Round {memory.clarification_rounds}"))
    audit_logger.log("CLARIFICATION_ASKED", anonymize_patient_id(memory.patient_id), memory.session_id, {"round": memory.clarification_rounds, "question": question}, "exploration")
    return memory, question

def generate_intake_summary(memory: SessionMemory) -> SessionMemory:
    p = memory.patient_data
    v = p.get("vitals", {})
    prompt = INTAKE_SUMMARY_V1.format(age=p.get("age"), chief_complaint=p.get("chief_complaint"), symptoms=memory.symptoms, severity_score=memory.severity_score, classification=memory.classification, bp=v.get("bp"), hr=v.get("hr"), temp=v.get("temp"), spo2=v.get("spo2"), medications=", ".join(p.get("medications", [])) or "none", allergies=", ".join(p.get("allergies", [])) or "none", escalated=memory.final_outcome == "escalate", escalation_reason=memory.escalation_reason or "N/A")
    result = _parse_json(_call_llm(prompt))
    memory.intake_note = result.get("intake_note", "Intake complete.")
    memory.physician_alerts = result.get("physician_alerts", [])
    if memory.drug_interactions: memory.physician_alerts.append(f"{len(memory.drug_interactions)} drug interaction(s) detected")
    if memory.allergy_conflicts: memory.physician_alerts.append(f"{len(memory.allergy_conflicts)} allergy conflict(s) detected")
    memory.add_step(ReasoningStep("generate_summary", "pattern_recognition", {}, result, 0.9))
    audit_logger.log("SUMMARY_GENERATED", anonymize_patient_id(memory.patient_id), memory.session_id, {"priority": result.get("priority_flag")}, "summary")
    return memory
