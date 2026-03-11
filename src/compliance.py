"""PHI redaction and compliance utilities."""
import re, hashlib
from typing import Any

PHI_FIELDS = {"name", "dob", "mrn", "phone", "email", "ssn", "address"}
PHI_PATTERNS = [
    (re.compile(r'\b\d{3}-\d{2}-\d{4}\b'), "[SSN-REDACTED]"),
    (re.compile(r'\b\d{10}\b'), "[PHONE-REDACTED]"),
    (re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'), "[EMAIL-REDACTED]"),
    (re.compile(r'\b\d{1,2}/\d{1,2}/\d{2,4}\b'), "[DOB-REDACTED]"),
    (re.compile(r'\bMRN[-:]?\s*\w+\b', re.IGNORECASE), "[MRN-REDACTED]"),
]

def redact_phi(data: dict[str, Any]) -> dict[str, Any]:
    redacted = {}
    for key, value in data.items():
        if key.lower() in PHI_FIELDS:
            redacted[key] = "[REDACTED]"
        elif isinstance(value, str):
            redacted[key] = _redact_patterns(value)
        elif isinstance(value, dict):
            redacted[key] = redact_phi(value)
        elif isinstance(value, list):
            redacted[key] = [redact_phi(i) if isinstance(i, dict) else _redact_patterns(i) if isinstance(i, str) else i for i in value]
        else:
            redacted[key] = value
    return redacted

def _redact_patterns(text: str) -> str:
    for pattern, replacement in PHI_PATTERNS:
        text = pattern.sub(replacement, text)
    return text

def anonymize_patient_id(patient_id: str) -> str:
    return "AID-" + hashlib.sha256(patient_id.encode()).hexdigest()[:8].upper()

def is_phi_safe(log_entry: dict[str, Any]) -> bool:
    entry_str = str(log_entry)
    for pattern, _ in PHI_PATTERNS:
        if pattern.search(entry_str):
            return False
    return True
