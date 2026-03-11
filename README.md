# Clinical Workflow AI Agent

A production-grade clinical pre-visit intake agent demonstrating reliable AI engineering, structured multi-mode reasoning, audit-ready logging, and measurable performance.

Built as a portfolio project for AI Agent Engineer roles.

---

## Results

| Metric | Score |
|---|---|
| Overall Accuracy | **100%** (15/15) |
| Escalation Precision | **100%** |
| Escalation Recall | **100%** |
| Escalation F1 | **100%** |
| Completion Rate | **100%** |
| Error Rate | **0%** |

---

## What It Does

Runs a complete pre-visit intake workflow for each patient:

1. **Lookup** — fetches patient record from mock EHR, checks drug interactions and allergy conflicts
2. **Pattern Recognition** — classifies symptoms, assigns severity score 1-10, identifies red flags
3. **Escalate** — immediately alerts physician if severity >= 7 or critical vitals detected
4. **Exploration** — if complaint is vague, asks one targeted clarifying question and re-classifies
5. **Summary** — generates SOAP-style intake note and physician alerts
6. **Evaluation** — scores accuracy, precision, recall, F1 across all 15 simulated patients

---

## Architecture

```
clinical_agent/
├── main.py                     # Entry point
├── config/config.yaml          # Agent config and versioning
├── data/patients.json          # 15 HIPAA-safe mock patients
├── src/
│   ├── agent.py                # Orchestrator with full branching logic
│   ├── reasoning.py            # 3 reasoning modes (Lookup, Pattern, Exploration)
│   ├── prompts.py              # Versioned prompt templates v1.0.0
│   ├── memory.py               # Session state and reasoning chain
│   ├── mock_api.py             # Mock EHR API with retry logic
│   ├── evaluator.py            # Metrics: accuracy, precision, recall, F1
│   ├── audit_logger.py         # JSONL audit trail, PHI-safe
│   └── compliance.py           # PHI redaction, SHA-256 patient ID hashing
├── ClinicalAgentDashboard.jsx  # React evaluation dashboard
├── logs/                       # audit.jsonl, app.log (auto-generated)
└── reports/                    # evaluation_report.json (auto-generated)
```

---

## Reasoning Modes

| Mode | When | What happens |
|---|---|---|
| **Lookup** | Always first | Fetch EHR, check drug interactions and allergy conflicts |
| **Pattern Recognition** | After lookup | LLM classifies symptoms, severity score, red flags |
| **Exploration** | Complaint specificity < 0.6 | Generate clarifying question, re-classify after response |

### Decision Flow

```
Patient Arrives
      |
      v
[LOOKUP] Fetch EHR + drug interactions + allergy conflicts
      |
      v
[CLASSIFY] Severity 1-10 + red flags + complaint specificity
      |
      v
[ESCALATE?] severity >= 7 or critical vitals --> YES --> Alert physician
      |
      NO
      |
      v
[SPECIFIC?] complaint_specificity >= 0.6 --> YES --> Generate intake note --> COMPLETE
      |
      NO (max 2 rounds)
      |
      v
[CLARIFY] Ask one question --> re-classify --> re-check escalation
      |
      v
Generate intake note --> CLARIFY
```

---

## Escalation Criteria

Immediate escalation triggered by any of:
- Severity score >= 7/10
- SpO2 < 94%
- Systolic BP > 180 or < 90
- HR > 120 or < 50
- Red flags: chest pain, neurological symptoms, acute dyspnea, confusion
- Active allergy conflict with current medications

---

## Setup

**Requirements**
```bash
pip3 install pyyaml
```

**Run in Mock Mode (no API key needed)**
```bash
git clone https://github.com/AdityaBhosle07/clinical-agent.git
cd clinical-agent
mkdir -p logs reports
python3 main.py
```

**Run with Live Gemini (free)**

Get a free key at https://aistudio.google.com/app/apikey

```bash
pip3 install google-generativeai
export GEMINI_API_KEY=your_key_here
python3 main.py
```

---

## React Dashboard

```bash
npx create-react-app clinical-dashboard
cd clinical-dashboard
npm install recharts
```

Replace `src/App.js` with `ClinicalAgentDashboard.jsx`, then:

```bash
npm start
# Opens at localhost:3000
```

---

## Compliance Design

- All PHI fields (`name`, `mrn`, `dob`, `phone`, `email`) redacted before any log write
- Patient IDs one-way hashed with SHA-256 in all audit entries
- PHI regex patterns scan for SSNs, phone numbers, emails, DOBs before writing
- Every audit entry includes `agent_version` and `prompt_version` for full traceability
- Mock patient data uses `REDACTED` for all PII fields

---

## Audit Log Format

```json
{
  "timestamp": "2026-03-10T21:52:12Z",
  "event_id": "uuid",
  "session_id": "c9132a4f",
  "patient_id": "AID-4949FC15",
  "event_type": "ESCALATION_CHECK",
  "reasoning_step": "pattern_recognition",
  "agent_version": "1.0.0",
  "prompt_version": "1.0.0",
  "data": { "should_escalate": true, "urgency_level": "immediate" }
}
```

---

## Extending

- **Swap LLM** — change `_call_llm()` in `reasoning.py` to OpenAI, Anthropic, or any provider
- **Add reasoning modes** — add functions to `reasoning.py`, wire into `agent.py`
- **Real patient input** — replace simulated responses in `agent.py` with async input
- **Real EHR** — replace `mock_api.py` with FHIR API calls

---

## Author

**Aditya Bhosle** — AI Engineer & Software Engineer, New York

[GitHub](https://github.com/AdityaBhosle07) · [Portfolio](https://adityabhosle-blckoqn.gamma.site/) · [LinkedIn](https://linkedin.com/in/aditya-bhosle)
