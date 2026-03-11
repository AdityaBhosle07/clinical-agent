"""Audit-ready JSONL logging. All entries are PHI-safe and versioned."""
import json, logging, uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from src.compliance import redact_phi, is_phi_safe

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.FileHandler("logs/app.log"), logging.StreamHandler()]
)
logger = logging.getLogger("ClinicalAgent")
AUDIT_LOG_PATH = Path("logs/audit.jsonl")
AGENT_VERSION = "1.0.0"
PROMPT_VERSION = "1.0.0"

class AuditLogger:
    def __init__(self) -> None:
        AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    def log(self, event_type: str, patient_id: str, session_id: str, data: dict[str, Any], reasoning_step: str | None = None) -> None:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_id": str(uuid.uuid4()),
            "session_id": session_id,
            "patient_id": patient_id,
            "event_type": event_type,
            "reasoning_step": reasoning_step,
            "agent_version": AGENT_VERSION,
            "prompt_version": PROMPT_VERSION,
            "data": redact_phi(data),
        }
        if not is_phi_safe(entry):
            logger.warning(f"PHI detected — blocking write. Event: {event_type}")
            return
        with open(AUDIT_LOG_PATH, "a") as f:
            f.write(json.dumps(entry) + "\n")
        logger.info(f"AUDIT | {event_type} | session={session_id} | patient={patient_id}")

audit_logger = AuditLogger()
