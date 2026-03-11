import { useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, RadialBarChart, RadialBar, PieChart, Pie } from "recharts";

const REPORT = {
  generated_at: "2026-03-10T21:52:12.420584",
  total_patients: 15,
  overall_accuracy: 1.0,
  completion_rate: 1.0,
  error_rate: 0.0,
  avg_clarification_rounds: 0.53,
  escalation_metrics: { precision: 1.0, recall: 1.0, f1_score: 1.0, true_positives: 5, false_positives: 0, false_negatives: 0 },
  outcome_accuracy: { escalate: 1.0, complete: 1.0, clarify: 1.0 },
  per_patient_results: [
    { patient_id: "PT-001", expected: "escalate", predicted: "escalate", correct: true, severity_score: 8, red_flags: ["chest pain", "shortness of breath"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-002", expected: "complete", predicted: "complete", correct: true, severity_score: 4, red_flags: ["chest pain"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-003", expected: "clarify", predicted: "clarify", correct: true, severity_score: 3, red_flags: [], reasoning_steps: 10, reasoning_modes: ["exploration", "lookup", "pattern_recognition"], clarification_rounds: 2, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-004", expected: "escalate", predicted: "escalate", correct: true, severity_score: 8, red_flags: ["chest pain", "vision changes", "severe headache"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-005", expected: "complete", predicted: "complete", correct: true, severity_score: 4, red_flags: ["chest pain"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-006", expected: "clarify", predicted: "clarify", correct: true, severity_score: 3, red_flags: [], reasoning_steps: 10, reasoning_modes: ["exploration", "lookup", "pattern_recognition"], clarification_rounds: 2, drug_interactions: 1, allergy_conflicts: 0 },
    { patient_id: "PT-007", expected: "complete", predicted: "complete", correct: true, severity_score: 4, red_flags: ["chest pain"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-008", expected: "escalate", predicted: "escalate", correct: true, severity_score: 8, red_flags: ["chest pain", "confusion", "arm weakness"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-009", expected: "clarify", predicted: "clarify", correct: true, severity_score: 3, red_flags: [], reasoning_steps: 10, reasoning_modes: ["exploration", "lookup", "pattern_recognition"], clarification_rounds: 2, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-010", expected: "complete", predicted: "complete", correct: true, severity_score: 4, red_flags: ["chest pain"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-011", expected: "escalate", predicted: "escalate", correct: true, severity_score: 8, red_flags: ["chest pain", "difficulty breathing", "low_spo2"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-012", expected: "complete", predicted: "complete", correct: true, severity_score: 4, red_flags: ["chest pain"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-013", expected: "escalate", predicted: "escalate", correct: true, severity_score: 8, red_flags: ["chest pain", "chest tightness", "sweating"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-014", expected: "clarify", predicted: "clarify", correct: true, severity_score: 3, red_flags: [], reasoning_steps: 10, reasoning_modes: ["exploration", "lookup", "pattern_recognition"], clarification_rounds: 2, drug_interactions: 0, allergy_conflicts: 0 },
    { patient_id: "PT-015", expected: "complete", predicted: "complete", correct: true, severity_score: 4, red_flags: ["chest pain"], reasoning_steps: 4, reasoning_modes: ["lookup", "pattern_recognition"], clarification_rounds: 0, drug_interactions: 0, allergy_conflicts: 0 },
  ]
};

const OUTCOME_CONFIG = {
  escalate: { color: "#ef4444", bg: "rgba(239,68,68,0.12)", label: "ESCALATE", icon: "⚠" },
  complete: { color: "#22c55e", bg: "rgba(34,197,94,0.12)", label: "COMPLETE", icon: "✓" },
  clarify:  { color: "#f59e0b", bg: "rgba(245,158,11,0.12)", label: "CLARIFY",  icon: "?" },
};

const MODE_COLOR = { lookup: "#60a5fa", pattern_recognition: "#a78bfa", exploration: "#34d399" };

function OutcomeBadge({ outcome }) {
  const c = OUTCOME_CONFIG[outcome] || {};
  return (
    <span style={{
      background: c.bg, color: c.color,
      border: `1px solid ${c.color}40`,
      padding: "2px 10px", borderRadius: 4,
      fontSize: 11, fontWeight: 700, letterSpacing: 1,
      fontFamily: "'IBM Plex Mono', monospace"
    }}>{c.icon} {c.label}</span>
  );
}

function MetricGauge({ label, value, color }) {
  const pct = Math.round(value * 100);
  const r = 38, circ = 2 * Math.PI * r;
  const dash = (pct / 100) * circ;
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
      <svg width={100} height={100} viewBox="0 0 100 100">
        <circle cx={50} cy={50} r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={8} />
        <circle cx={50} cy={50} r={r} fill="none" stroke={color} strokeWidth={8}
          strokeDasharray={`${dash} ${circ}`} strokeDashoffset={circ / 4}
          strokeLinecap="round" style={{ transition: "stroke-dasharray 1s ease" }} />
        <text x={50} y={50} textAnchor="middle" dominantBaseline="middle"
          fill={color} fontSize={18} fontWeight={800} fontFamily="'IBM Plex Mono', monospace">
          {pct}%
        </text>
      </svg>
      <span style={{ fontSize: 11, color: "rgba(255,255,255,0.5)", letterSpacing: 1, textTransform: "uppercase", fontFamily: "'IBM Plex Mono', monospace" }}>{label}</span>
    </div>
  );
}

function SeverityBar({ score }) {
  const color = score >= 7 ? "#ef4444" : score >= 5 ? "#f59e0b" : "#22c55e";
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
      <div style={{ flex: 1, height: 6, background: "rgba(255,255,255,0.06)", borderRadius: 3, overflow: "hidden" }}>
        <div style={{ width: `${(score / 10) * 100}%`, height: "100%", background: color, borderRadius: 3, transition: "width 0.6s ease" }} />
      </div>
      <span style={{ fontSize: 11, color, fontFamily: "'IBM Plex Mono', monospace", minWidth: 16 }}>{score}</span>
    </div>
  );
}

export default function Dashboard() {
  const [selected, setSelected] = useState(null);
  const p = REPORT;

  const outcomeDist = [
    { name: "Escalate", value: p.per_patient_results.filter(r => r.predicted === "escalate").length, color: "#ef4444" },
    { name: "Complete", value: p.per_patient_results.filter(r => r.predicted === "complete").length, color: "#22c55e" },
    { name: "Clarify",  value: p.per_patient_results.filter(r => r.predicted === "clarify").length,  color: "#f59e0b" },
  ];

  const severityData = p.per_patient_results.map(r => ({
    id: r.patient_id.replace("PT-", ""),
    severity: r.severity_score,
    color: r.severity_score >= 7 ? "#ef4444" : r.severity_score >= 5 ? "#f59e0b" : "#22c55e"
  }));

  const escMetrics = [
    { name: "Precision", value: p.escalation_metrics.precision * 100 },
    { name: "Recall",    value: p.escalation_metrics.recall * 100 },
    { name: "F1 Score",  value: p.escalation_metrics.f1_score * 100 },
  ];

  const sel = selected != null ? p.per_patient_results[selected] : null;

  return (
    <div style={{
      minHeight: "100vh", background: "#080c14",
      color: "#e2e8f0", fontFamily: "'IBM Plex Sans', 'Segoe UI', sans-serif",
      padding: "0 0 60px 0"
    }}>
      {/* Header */}
      <div style={{
        borderBottom: "1px solid rgba(255,255,255,0.06)",
        padding: "20px 32px", display: "flex", alignItems: "center", justifyContent: "space-between",
        background: "rgba(255,255,255,0.02)"
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <div style={{
            width: 36, height: 36, borderRadius: 8,
            background: "linear-gradient(135deg, #3b82f6, #8b5cf6)",
            display: "flex", alignItems: "center", justifyContent: "center",
            fontSize: 18
          }}>⚕</div>
          <div>
            <div style={{ fontWeight: 800, fontSize: 15, letterSpacing: 0.5 }}>ClinicalAgent</div>
            <div style={{ fontSize: 11, color: "rgba(255,255,255,0.35)", fontFamily: "'IBM Plex Mono', monospace" }}>Pre-Visit Intake · v1.0.0 · Mock Mode</div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 20, alignItems: "center" }}>
          <div style={{ textAlign: "right" }}>
            <div style={{ fontSize: 11, color: "rgba(255,255,255,0.35)", fontFamily: "'IBM Plex Mono', monospace" }}>Generated</div>
            <div style={{ fontSize: 12, color: "rgba(255,255,255,0.6)", fontFamily: "'IBM Plex Mono', monospace" }}>2026-03-10 21:52</div>
          </div>
          <div style={{
            padding: "6px 14px", borderRadius: 6,
            background: "rgba(34,197,94,0.12)", border: "1px solid rgba(34,197,94,0.3)",
            color: "#22c55e", fontSize: 12, fontWeight: 700, fontFamily: "'IBM Plex Mono', monospace"
          }}>● LIVE</div>
        </div>
      </div>

      <div style={{ padding: "28px 32px", display: "flex", flexDirection: "column", gap: 24 }}>

        {/* Top KPI row */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: 16 }}>
          {[
            { label: "Total Patients", value: p.total_patients, unit: "", color: "#60a5fa" },
            { label: "Accuracy", value: "100", unit: "%", color: "#22c55e" },
            { label: "Completion Rate", value: "100", unit: "%", color: "#22c55e" },
            { label: "Escalation F1", value: "100", unit: "%", color: "#a78bfa" },
            { label: "Avg Clarifications", value: p.avg_clarification_rounds, unit: "×", color: "#f59e0b" },
          ].map((k, i) => (
            <div key={i} style={{
              background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)",
              borderRadius: 12, padding: "18px 20px"
            }}>
              <div style={{ fontSize: 11, color: "rgba(255,255,255,0.4)", letterSpacing: 1, textTransform: "uppercase", marginBottom: 10, fontFamily: "'IBM Plex Mono', monospace" }}>{k.label}</div>
              <div style={{ fontSize: 30, fontWeight: 800, color: k.color, lineHeight: 1 }}>
                {k.value}<span style={{ fontSize: 16, fontWeight: 500, color: "rgba(255,255,255,0.4)" }}>{k.unit}</span>
              </div>
            </div>
          ))}
        </div>

        {/* Charts row */}
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 16 }}>

          {/* Outcome distribution */}
          <div style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)", borderRadius: 12, padding: "20px" }}>
            <div style={{ fontSize: 12, fontWeight: 700, letterSpacing: 1, textTransform: "uppercase", color: "rgba(255,255,255,0.5)", marginBottom: 16, fontFamily: "'IBM Plex Mono', monospace" }}>Outcome Distribution</div>
            <div style={{ display: "flex", justifyContent: "center" }}>
              <PieChart width={180} height={180}>
                <Pie data={outcomeDist} cx={90} cy={90} innerRadius={50} outerRadius={80} paddingAngle={3} dataKey="value">
                  {outcomeDist.map((e, i) => <Cell key={i} fill={e.color} />)}
                </Pie>
                <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 8 }} />
              </PieChart>
            </div>
            <div style={{ display: "flex", justifyContent: "center", gap: 16, marginTop: 8 }}>
              {outcomeDist.map((d, i) => (
                <div key={i} style={{ display: "flex", alignItems: "center", gap: 6 }}>
                  <div style={{ width: 8, height: 8, borderRadius: 2, background: d.color }} />
                  <span style={{ fontSize: 11, color: "rgba(255,255,255,0.5)", fontFamily: "'IBM Plex Mono', monospace" }}>{d.name} ({d.value})</span>
                </div>
              ))}
            </div>
          </div>

          {/* Severity by patient */}
          <div style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)", borderRadius: 12, padding: "20px" }}>
            <div style={{ fontSize: 12, fontWeight: 700, letterSpacing: 1, textTransform: "uppercase", color: "rgba(255,255,255,0.5)", marginBottom: 16, fontFamily: "'IBM Plex Mono', monospace" }}>Severity by Patient</div>
            <ResponsiveContainer width="100%" height={160}>
              <BarChart data={severityData} barSize={12}>
                <XAxis dataKey="id" tick={{ fill: "rgba(255,255,255,0.3)", fontSize: 10, fontFamily: "IBM Plex Mono" }} axisLine={false} tickLine={false} />
                <YAxis domain={[0, 10]} tick={{ fill: "rgba(255,255,255,0.3)", fontSize: 10 }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ background: "#0f172a", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 8 }} labelFormatter={(v) => `PT-${v}`} />
                <Bar dataKey="severity" radius={[3, 3, 0, 0]}>
                  {severityData.map((e, i) => <Cell key={i} fill={e.color} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Escalation metrics */}
          <div style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)", borderRadius: 12, padding: "20px" }}>
            <div style={{ fontSize: 12, fontWeight: 700, letterSpacing: 1, textTransform: "uppercase", color: "rgba(255,255,255,0.5)", marginBottom: 20, fontFamily: "'IBM Plex Mono', monospace" }}>Escalation Performance</div>
            <div style={{ display: "flex", justifyContent: "space-around" }}>
              <MetricGauge label="Precision" value={1.0} color="#a78bfa" />
              <MetricGauge label="Recall" value={1.0} color="#60a5fa" />
              <MetricGauge label="F1" value={1.0} color="#34d399" />
            </div>
            <div style={{ display: "flex", justifyContent: "center", gap: 16, marginTop: 12 }}>
              {[["TP", 5, "#22c55e"], ["FP", 0, "#ef4444"], ["FN", 0, "#f59e0b"]].map(([l, v, c]) => (
                <div key={l} style={{ textAlign: "center" }}>
                  <div style={{ fontSize: 18, fontWeight: 800, color: c, fontFamily: "'IBM Plex Mono', monospace" }}>{v}</div>
                  <div style={{ fontSize: 10, color: "rgba(255,255,255,0.35)", fontFamily: "'IBM Plex Mono', monospace" }}>{l}</div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Patient table */}
        <div style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)", borderRadius: 12, overflow: "hidden" }}>
          <div style={{ padding: "16px 20px", borderBottom: "1px solid rgba(255,255,255,0.06)", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
            <div style={{ fontSize: 12, fontWeight: 700, letterSpacing: 1, textTransform: "uppercase", color: "rgba(255,255,255,0.5)", fontFamily: "'IBM Plex Mono', monospace" }}>Per-Patient Results</div>
            <div style={{ fontSize: 11, color: "rgba(255,255,255,0.3)", fontFamily: "'IBM Plex Mono', monospace" }}>Click row for details</div>
          </div>

          {/* Table header */}
          <div style={{
            display: "grid", gridTemplateColumns: "80px 110px 110px 70px 120px 140px 100px 80px",
            padding: "10px 20px", borderBottom: "1px solid rgba(255,255,255,0.04)",
            fontSize: 10, color: "rgba(255,255,255,0.3)", letterSpacing: 1, textTransform: "uppercase",
            fontFamily: "'IBM Plex Mono', monospace"
          }}>
            <span>Patient</span><span>Expected</span><span>Predicted</span><span>Correct</span>
            <span>Severity</span><span>Red Flags</span><span>Modes Used</span><span>Steps</span>
          </div>

          {p.per_patient_results.map((r, i) => (
            <div key={i}
              onClick={() => setSelected(selected === i ? null : i)}
              style={{
                display: "grid", gridTemplateColumns: "80px 110px 110px 70px 120px 140px 100px 80px",
                padding: "12px 20px", borderBottom: "1px solid rgba(255,255,255,0.03)",
                cursor: "pointer", transition: "background 0.15s",
                background: selected === i ? "rgba(59,130,246,0.08)" : "transparent",
              }}
              onMouseEnter={e => { if (selected !== i) e.currentTarget.style.background = "rgba(255,255,255,0.02)" }}
              onMouseLeave={e => { if (selected !== i) e.currentTarget.style.background = "transparent" }}
            >
              <span style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 12, color: "#60a5fa", fontWeight: 700 }}>{r.patient_id}</span>
              <span><OutcomeBadge outcome={r.expected} /></span>
              <span><OutcomeBadge outcome={r.predicted} /></span>
              <span style={{ color: r.correct ? "#22c55e" : "#ef4444", fontFamily: "'IBM Plex Mono', monospace", fontSize: 13, fontWeight: 700 }}>
                {r.correct ? "✓" : "✗"}
              </span>
              <div style={{ paddingRight: 16 }}><SeverityBar score={r.severity_score} /></div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 3 }}>
                {r.red_flags.slice(0, 2).map((f, fi) => (
                  <span key={fi} style={{
                    fontSize: 9, padding: "1px 5px", borderRadius: 3,
                    background: "rgba(239,68,68,0.1)", color: "#ef4444", border: "1px solid rgba(239,68,68,0.2)",
                    fontFamily: "'IBM Plex Mono', monospace", whiteSpace: "nowrap"
                  }}>{f}</span>
                ))}
                {r.red_flags.length > 2 && <span style={{ fontSize: 9, color: "rgba(255,255,255,0.3)", fontFamily: "'IBM Plex Mono', monospace" }}>+{r.red_flags.length - 2}</span>}
                {r.red_flags.length === 0 && <span style={{ fontSize: 9, color: "rgba(255,255,255,0.2)", fontFamily: "'IBM Plex Mono', monospace" }}>none</span>}
              </div>
              <div style={{ display: "flex", gap: 3 }}>
                {r.reasoning_modes.map((m, mi) => (
                  <div key={mi} style={{
                    width: 8, height: 8, borderRadius: 2,
                    background: MODE_COLOR[m] || "#888",
                    title: m
                  }} title={m} />
                ))}
              </div>
              <span style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 12, color: "rgba(255,255,255,0.5)" }}>{r.reasoning_steps}</span>
            </div>
          ))}
        </div>

        {/* Detail panel */}
        {sel && (
          <div style={{
            background: "rgba(59,130,246,0.05)", border: "1px solid rgba(59,130,246,0.2)",
            borderRadius: 12, padding: "20px 24px",
            animation: "fadeIn 0.2s ease"
          }}>
            <style>{`@keyframes fadeIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }`}</style>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 16 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <span style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 16, fontWeight: 800, color: "#60a5fa" }}>{sel.patient_id}</span>
                <OutcomeBadge outcome={sel.predicted} />
              </div>
              <button onClick={() => setSelected(null)} style={{ background: "none", border: "none", color: "rgba(255,255,255,0.3)", cursor: "pointer", fontSize: 18 }}>×</button>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16 }}>
              {[
                ["Severity Score", `${sel.severity_score}/10`],
                ["Reasoning Steps", sel.reasoning_steps],
                ["Clarification Rounds", sel.clarification_rounds],
                ["Drug Interactions", sel.drug_interactions],
              ].map(([l, v]) => (
                <div key={l} style={{ background: "rgba(255,255,255,0.03)", borderRadius: 8, padding: "12px 16px" }}>
                  <div style={{ fontSize: 10, color: "rgba(255,255,255,0.35)", marginBottom: 6, fontFamily: "'IBM Plex Mono', monospace", textTransform: "uppercase", letterSpacing: 1 }}>{l}</div>
                  <div style={{ fontSize: 22, fontWeight: 800, color: "#e2e8f0", fontFamily: "'IBM Plex Mono', monospace" }}>{v}</div>
                </div>
              ))}
            </div>
            <div style={{ marginTop: 14 }}>
              <div style={{ fontSize: 10, color: "rgba(255,255,255,0.35)", marginBottom: 8, fontFamily: "'IBM Plex Mono', monospace", textTransform: "uppercase", letterSpacing: 1 }}>Reasoning Modes</div>
              <div style={{ display: "flex", gap: 8 }}>
                {sel.reasoning_modes.map((m, i) => (
                  <span key={i} style={{
                    padding: "4px 12px", borderRadius: 6, fontSize: 11, fontWeight: 700,
                    background: `${MODE_COLOR[m]}20`, color: MODE_COLOR[m],
                    border: `1px solid ${MODE_COLOR[m]}40`,
                    fontFamily: "'IBM Plex Mono', monospace"
                  }}>{m.replace("_", " ")}</span>
                ))}
              </div>
            </div>
            {sel.red_flags.length > 0 && (
              <div style={{ marginTop: 14 }}>
                <div style={{ fontSize: 10, color: "rgba(255,255,255,0.35)", marginBottom: 8, fontFamily: "'IBM Plex Mono', monospace", textTransform: "uppercase", letterSpacing: 1 }}>Red Flags</div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {sel.red_flags.map((f, i) => (
                    <span key={i} style={{
                      padding: "4px 12px", borderRadius: 6, fontSize: 11,
                      background: "rgba(239,68,68,0.1)", color: "#ef4444",
                      border: "1px solid rgba(239,68,68,0.2)",
                      fontFamily: "'IBM Plex Mono', monospace"
                    }}>{f}</span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Legend */}
        <div style={{ display: "flex", gap: 24, alignItems: "center", padding: "0 4px" }}>
          <span style={{ fontSize: 11, color: "rgba(255,255,255,0.25)", fontFamily: "'IBM Plex Mono', monospace" }}>Reasoning modes:</span>
          {Object.entries(MODE_COLOR).map(([m, c]) => (
            <div key={m} style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <div style={{ width: 10, height: 10, borderRadius: 2, background: c }} />
              <span style={{ fontSize: 11, color: "rgba(255,255,255,0.4)", fontFamily: "'IBM Plex Mono', monospace" }}>{m.replace("_", " ")}</span>
            </div>
          ))}
        </div>

      </div>
    </div>
  );
}
