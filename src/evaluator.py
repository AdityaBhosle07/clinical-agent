"""Evaluation engine — accuracy, precision, recall, F1 across all patients."""
import json, logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger("ClinicalAgent.Evaluator")

def evaluate(results: list[dict], patients: list[dict]) -> dict:
    expected_map = {p["patient_id"]: p["expected_outcome"] for p in patients}
    per_patient = []
    tp = fp = fn = 0
    correct = 0

    for r in results:
        pid = r["patient_id"]
        expected = expected_map.get(pid, "unknown")
        predicted = r["final_outcome"]
        is_correct = expected == predicted
        if is_correct: correct += 1
        if expected == "escalate" and predicted == "escalate": tp += 1
        elif expected != "escalate" and predicted == "escalate": fp += 1
        elif expected == "escalate" and predicted != "escalate": fn += 1
        per_patient.append({
            "patient_id": pid,
            "expected": expected,
            "predicted": predicted,
            "correct": is_correct,
            "severity_score": r["severity_score"],
            "red_flags": r["red_flags"],
            "reasoning_steps": r["reasoning_steps"],
            "reasoning_modes": r["reasoning_modes"],
            "clarification_rounds": r["clarification_rounds"],
            "drug_interactions": r["drug_interactions"],
            "allergy_conflicts": r["allergy_conflicts"],
        })

    n = len(results)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    accuracy = correct / n if n > 0 else 0.0
    completion_rate = sum(1 for r in results if r["final_outcome"] in ("complete", "clarify", "escalate")) / n if n > 0 else 0.0
    avg_clarifications = sum(r["clarification_rounds"] for r in results) / n if n > 0 else 0.0

    outcomes = {"escalate": 0, "complete": 0, "clarify": 0}
    for p in per_patient:
        if p["expected"] in outcomes and p["correct"]: outcomes[p["expected"]] += 1
    total_per_outcome = {"escalate": sum(1 for p in per_patient if p["expected"] == "escalate"),
                         "complete": sum(1 for p in per_patient if p["expected"] == "complete"),
                         "clarify": sum(1 for p in per_patient if p["expected"] == "clarify")}
    outcome_accuracy = {k: (outcomes[k] / total_per_outcome[k] if total_per_outcome[k] > 0 else 0.0) for k in outcomes}

    confusion = {}
    for p in per_patient:
        exp = p["expected"]
        pred = p["predicted"]
        if exp not in confusion: confusion[exp] = {}
        confusion[exp][pred] = confusion[exp].get(pred, 0) + 1

    report = {
        "generated_at": datetime.utcnow().isoformat(),
        "total_patients": n,
        "overall_accuracy": round(accuracy, 4),
        "completion_rate": round(completion_rate, 4),
        "error_rate": round(1 - completion_rate, 4),
        "avg_clarification_rounds": round(avg_clarifications, 2),
        "escalation_metrics": {"precision": round(precision, 4), "recall": round(recall, 4), "f1_score": round(f1, 4), "true_positives": tp, "false_positives": fp, "false_negatives": fn},
        "outcome_accuracy": {k: round(v, 4) for k, v in outcome_accuracy.items()},
        "confusion_matrix": confusion,
        "per_patient_results": per_patient,
    }

    Path("reports").mkdir(exist_ok=True)
    Path("reports/evaluation_report.json").write_text(json.dumps(report, indent=2))
    Path("reports/raw_results.json").write_text(json.dumps(results, indent=2))
    return report

def print_report(report: dict) -> None:
    print("\n" + "="*60)
    print("  CLINICAL WORKFLOW AGENT — EVALUATION REPORT")
    print("="*60)
    print(f"  Total Patients:     {report['total_patients']}")
    print(f"  Overall Accuracy:   {report['overall_accuracy']*100:.1f}%")
    print(f"  Completion Rate:    {report['completion_rate']*100:.1f}%")
    print(f"  Error Rate:         {report['error_rate']*100:.1f}%")
    print(f"  Avg Clarifications: {report['avg_clarification_rounds']}")
    print()
    em = report["escalation_metrics"]
    print("  ESCALATION PERFORMANCE")
    print(f"  Precision:  {em['precision']*100:.1f}%")
    print(f"  Recall:     {em['recall']*100:.1f}%")
    print(f"  F1 Score:   {em['f1_score']*100:.1f}%")
    print(f"  TP: {em['true_positives']}  FP: {em['false_positives']}  FN: {em['false_negatives']}")
    print()
    print(f"  {'Patient':<10} {'Expected':<13} {'Predicted':<13} {'Correct':<8} {'Severity':<10} {'Flags'}")
    print("  " + "-"*75)
    for p in report["per_patient_results"]:
        mark = "YES" if p["correct"] else "NO "
        print(f"  {p['patient_id']:<10} {p['expected']:<13} {p['predicted']:<13} {mark:<8} {p['severity_score']:<10} {p['red_flags']}")
    print("="*60 + "\n")
