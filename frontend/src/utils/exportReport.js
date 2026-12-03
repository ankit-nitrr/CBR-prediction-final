import { jsPDF } from "jspdf";

export function exportPredictionCSV(soilInput, prediction) {
  if (!prediction) return;
  const rows = [
    ["Parameter", "Value"],
    ["Region", soilInput.region || ""],
    ["State", soilInput.state || ""],
    ["Soil Type", soilInput.soil_type || ""],
    ["Soil Classification", soilInput.soil_classification || ""],
    ["Compaction Method", soilInput.compaction_method || ""],
    ["Gravel (%)", soilInput.gravel_pct ?? "Not Tested"],
    ["Sand (%)", soilInput.sand_pct ?? "Not Tested"],
    ["Fines (%)", soilInput.fines_pct ?? "Not Tested"],
    ["Liquid Limit (%)", soilInput.LL ?? "Not Tested"],
    ["Plastic Limit (%)", soilInput.PL ?? "Not Tested"],
    ["Plasticity Index (%)", soilInput.PI ?? "Not Tested"],
    ["MDD (g/cm3)", soilInput.MDD ?? "Not Tested"],
    ["OMC (%)", soilInput.OMC ?? "Not Tested"],
    ["Primary Model", prediction.primary_model],
    ["Predicted Soaked CBR (%)", prediction.predicted_cbr],
    ["90% Lower Bound (%)", prediction.lower_bound_90],
    ["90% Upper Bound (%)", prediction.upper_bound_90],
    ["Interval Width (%)", prediction.interval_width],
    ["Soil Reliability Index (0-100)", prediction.sri],
    ["Reliability Classification", prediction.reliability_classification],
    ["Model Disagreement (Std)", prediction.model_disagreement_std],
    ["Domain Distance (Mahalanobis)", prediction.domain_distance],
    ["Domain Assessment", prediction.domain_assessment],
  ];

  const csvContent = rows
    .map((r) => r.map((v) => `"${String(v).replace(/"/g, '""')}"`).join(","))
    .join("\n");

  const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", "cbr_prediction_report.csv");
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export function exportPredictionPDF(soilInput, prediction) {
  if (!prediction) return;
  const doc = new jsPDF();
  doc.setFont("helvetica", "bold");
  doc.setFontSize(14);
  doc.text("Intelligent CBR Prediction & Geotechnical Reliability Report", 14, 18);

  doc.setFont("helvetica", "normal");
  doc.setFontSize(9);
  doc.setTextColor(80, 90, 105);
  doc.text("NIT Raipur | Dept. of Civil Engineering | Closed-Loop ML Framework", 14, 24);

  doc.setDrawColor(200, 210, 220);
  doc.line(14, 28, 196, 28);

  doc.setTextColor(15, 41, 74);
  doc.setFont("helvetica", "bold");
  doc.setFontSize(11);
  doc.text("1. Prediction & Conformal Uncertainty Summary", 14, 36);

  doc.setFont("helvetica", "normal");
  doc.setFontSize(10);
  const summaryLines = [
    `Predicted Soaked CBR: ${prediction.predicted_cbr}% (Primary: ${prediction.primary_model})`,
    `90% Conformal Prediction Interval: [${prediction.lower_bound_90}%, ${prediction.upper_bound_90}%] (Width: ${prediction.interval_width}%)`,
    `Soil Reliability Index (SRI): ${prediction.sri} / 100 — ${prediction.reliability_classification}`,
    `Model Disagreement (Std Dev): ${prediction.model_disagreement_std}% | Domain Distance: ${prediction.domain_distance}`,
    `Input-Domain Assessment: ${prediction.domain_assessment}`,
  ];
  let y = 43;
  summaryLines.forEach((line) => {
    doc.text(line, 14, y);
    y += 6;
  });

  y += 4;
  doc.setFont("helvetica", "bold");
  doc.setFontSize(11);
  doc.text("2. Individual Algorithm Predictions", 14, y);
  y += 7;
  doc.setFont("helvetica", "normal");
  doc.setFontSize(10);
  (prediction.individual_models || []).forEach((m) => {
    doc.text(`• ${m.model}: ${m.predicted_cbr}%${m.is_primary ? " (Primary)" : ""}`, 16, y);
    y += 6;
  });

  y += 4;
  doc.setFont("helvetica", "bold");
  doc.setFontSize(11);
  doc.text("3. Input Soil Parameters", 14, y);
  y += 7;
  doc.setFont("helvetica", "normal");
  doc.setFontSize(9.5);
  const inputs = [
    `Location: ${soilInput.region || "-"}, ${soilInput.state || "-"} | Class: ${soilInput.soil_classification || "-"}`,
    `Grain Size: Gravel=${soilInput.gravel_pct ?? "N/A"}%, Sand=${soilInput.sand_pct ?? "N/A"}%, Fines=${soilInput.fines_pct ?? "N/A"}%`,
    `Atterberg: LL=${soilInput.LL ?? "N/A"}%, PL=${soilInput.PL ?? "N/A"}%, PI=${soilInput.PI ?? "N/A"}%`,
    `Compaction: MDD=${soilInput.MDD ?? "N/A"} g/cm3, OMC=${soilInput.OMC ?? "N/A"}%, Method=${soilInput.compaction_method || "-"}`,
  ];
  inputs.forEach((line) => {
    doc.text(line, 14, y);
    y += 6;
  });

  y += 6;
  doc.setFontSize(8);
  doc.setTextColor(110, 118, 129);
  doc.text(
    "Note: ML estimates support engineering screening and do not replace mandatory laboratory CBR testing for final pavement design.",
    14,
    y,
    { maxWidth: 182 }
  );

  doc.save("cbr_prediction_report.pdf");
}
