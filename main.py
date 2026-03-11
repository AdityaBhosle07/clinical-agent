"""Clinical Workflow Agent — entry point."""
import json, logging
from pathlib import Path
from src.agent import run_intake
from src.evaluator import evaluate, print_report

logging.getLogger("ClinicalAgent").setLevel(logging.WARNING)

def main():
    Path("logs").mkdir(exist_ok=True)
    Path("reports").mkdir(exist_ok=True)

    patients = json.loads(Path("data/patients.json").read_text())
    print(f"\nRunning intake for {len(patients)} patients...\n")

    results = []
    for i, patient in enumerate(patients):
        pid = patient["patient_id"]
        print(f"  [{i+1:02d}/{len(patients)}] Processing {pid}...", end=" ", flush=True)
        result = run_intake(pid)
        results.append(result)
        status = "✓" if result["final_outcome"] == patient["expected_outcome"] else "✗"
        print(f"{status} {result['final_outcome'].upper()} (severity={result['severity_score']})")

    report = evaluate(results, patients)
    print_report(report)
    print("  Reports saved to reports/")
    print("  Audit log saved to logs/audit.jsonl\n")

if __name__ == "__main__":
    main()
