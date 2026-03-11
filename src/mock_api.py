"""Mock EHR API — patient lookup, drug interactions, allergy checks."""
import json, random, time, logging
from pathlib import Path
from typing import Any

logger = logging.getLogger("ClinicalAgent.MockAPI")
PATIENTS_INDEX = {p["patient_id"]: p for p in json.loads(Path("data/patients.json").read_text())}

DRUG_INTERACTIONS = {
    ("warfarin", "aspirin"): "HIGH: Increased bleeding risk",
    ("warfarin", "ibuprofen"): "HIGH: Increased bleeding risk",
    ("digoxin", "furosemide"): "MODERATE: Electrolyte imbalance risk",
    ("lisinopril", "potassium"): "MODERATE: Hyperkalemia risk",
    ("sertraline", "tramadol"): "HIGH: Serotonin syndrome risk",
}

ALLERGY_CLASSES = {
    "penicillin": ["amoxicillin", "ampicillin"],
    "sulfa": ["sulfamethoxazole"],
    "aspirin": ["aspirin", "ibuprofen", "naproxen"],
    "ibuprofen": ["ibuprofen", "naproxen", "aspirin"],
    "codeine": ["codeine", "tramadol", "hydrocodone"],
}

def _delay(): time.sleep(random.uniform(0.05, 0.15))

def _retry(func, retries=3, backoff=0.5):
    for attempt in range(retries):
        try: return func()
        except Exception as e:
            if attempt == retries - 1: raise
            time.sleep(backoff * (2 ** attempt))

def fetch_patient(patient_id: str) -> dict[str, Any]:
    def _call():
        _delay()
        if patient_id not in PATIENTS_INDEX:
            raise ValueError(f"Patient {patient_id} not found")
        p = PATIENTS_INDEX[patient_id].copy()
        for f in ("name", "mrn"): p.pop(f, None)
        logger.info(f"API:fetch_patient | {patient_id} | ok")
        return p
    return _retry(_call)

def check_drug_interactions(medications: list[str]) -> list[dict[str, str]]:
    def _call():
        _delay()
        meds = [m.lower().strip() for m in medications]
        found = []
        for i, m1 in enumerate(meds):
            for m2 in meds[i+1:]:
                key = tuple(sorted([m1, m2]))
                if key in DRUG_INTERACTIONS:
                    found.append({"drug_1": m1, "drug_2": m2, "interaction": DRUG_INTERACTIONS[key]})
        logger.info(f"API:drug_interactions | found={len(found)}")
        return found
    return _retry(_call)

def check_allergy_conflicts(medications: list[str], allergies: list[str]) -> list[dict[str, str]]:
    def _call():
        _delay()
        meds = [m.lower().strip() for m in medications]
        conflicts = []
        for allergy in allergies:
            related = ALLERGY_CLASSES.get(allergy.lower(), [allergy.lower()])
            for med in meds:
                if any(r in med for r in related):
                    conflicts.append({"medication": med, "allergy": allergy.lower(), "severity": "HIGH"})
        logger.info(f"API:allergy_conflicts | found={len(conflicts)}")
        return conflicts
    return _retry(_call)
