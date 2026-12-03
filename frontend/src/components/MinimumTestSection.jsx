import React, { useState } from "react";
import { FlaskConical, ArrowRight, RefreshCw, AlertCircle, CheckCircle2 } from "lucide-react";
import { api } from "../api/client";
import { buildApiPayload } from "./PredictionToolSection";

export default function MinimumTestSection({ form }) {
  const [weights, setWeights] = useState({ alpha: 0.4, beta: 0.35, gamma: 0.25 });
  const [testsKnown, setTestsKnown] = useState({
    atterberg: true,
    sieve: false,
    proctor: false,
  });

  const [recResult, setRecResult] = useState(null);
  const [recLoading, setRecLoading] = useState(false);
  const [recError, setRecError] = useState("");

  // Closed-loop new measurements
  const [newMeas, setNewMeas] = useState({
    gravel_pct: 25,
    sand_pct: 45,
    fines_pct: 30,
    LL: 34,
    PL: 19,
    MDD: 2.04,
    OMC: 11.2,
  });
  const [updateResult, setUpdateResult] = useState(null);
  const [updateLoading, setUpdateLoading] = useState(false);

  const buildInitialForm = () => ({
    ...form,
    atterbergAvailable: testsKnown.atterberg,
    sieveAvailable: testsKnown.sieve,
    proctorAvailable: testsKnown.proctor,
  });

  const handleRecommend = async () => {
    setRecLoading(true);
    setRecError("");
    try {
      const soilPayload = buildApiPayload(buildInitialForm());
      const res = await api.recommendTest({
        soil: soilPayload,
        alpha: weights.alpha,
        beta: weights.beta,
        gamma: weights.gamma,
      });
      setRecResult(res);
    } catch (err) {
      setRecError(err.message);
    } finally {
      setRecLoading(false);
    }
  };

  const handleClosedLoopUpdate = async () => {
    setUpdateLoading(true);
    setRecError("");
    try {
      const initialSoil = buildApiPayload(buildInitialForm());
      const measurements = {};
      if (!testsKnown.sieve) {
        measurements.gravel_pct = Number(newMeas.gravel_pct);
        measurements.sand_pct = Number(newMeas.sand_pct);
        measurements.fines_pct = Number(newMeas.fines_pct);
      }
      if (!testsKnown.atterberg) {
        measurements.LL = Number(newMeas.LL);
        measurements.PL = Number(newMeas.PL);
      }
      if (!testsKnown.proctor) {
        measurements.MDD = Number(newMeas.MDD);
        measurements.OMC = Number(newMeas.OMC);
      }
      const res = await api.updatePrediction({
        initial_soil: initialSoil,
        new_measurements: measurements,
      });
      setUpdateResult(res);
    } catch (err) {
      setRecError(err.message);
    } finally {
      setUpdateLoading(false);
    }
  };

  return (
    <section id="test-recommendation" className="py-16 bg-slate-50 border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
        <div className="max-w-3xl">
          <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
            Phase X &amp; XI · Minimum-Test Verification Engine
          </span>
          <h2 className="text-2xl sm:text-3xl font-bold text-navy-900 mt-1">
            Which Laboratory Test Should You Perform Next?
          </h2>
          <p className="text-slate-600 mt-2 text-sm leading-relaxed">
            Select the laboratory tests already conducted. The engine dynamically computes the Test Selection Score
            (<span className="font-mono">TSS = ΔU / (α·Cost + β·Time + γ·Effort)</span>) using simulated
            uncertainty reductions and estimated testing burdens.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Controls */}
          <div className="lg:col-span-4 section-card p-6 space-y-5">
            <h3 className="text-sm font-bold text-navy-900">1. Available Laboratory Tests</h3>
            <div className="space-y-2.5 text-sm">
              {[
                { key: "atterberg", label: "Atterberg Limits (LL, PL, PI)" },
                { key: "sieve", label: "Sieve Analysis (Gravel, Sand, Fines)" },
                { key: "proctor", label: "Proctor Compaction (MDD, OMC)" },
              ].map((t) => (
                <label key={t.key} className="flex items-center gap-2.5 cursor-pointer text-slate-700">
                  <input
                    type="checkbox"
                    checked={testsKnown[t.key]}
                    onChange={(e) => setTestsKnown({ ...testsKnown, [t.key]: e.target.checked })}
                    className="rounded text-navy-900"
                  />
                  <span className="text-xs font-medium">{t.label}</span>
                </label>
              ))}
            </div>

            <div className="border-t border-slate-100 pt-4 space-y-3">
              <h4 className="text-xs font-bold text-slate-700 uppercase">Burden Weights (α, β, γ)</h4>
              {[
                { key: "alpha", label: "Cost Weight (α)" },
                { key: "beta", label: "Duration Weight (β)" },
                { key: "gamma", label: "Effort Weight (γ)" },
              ].map((w) => (
                <div key={w.key} className="flex items-center justify-between gap-2 text-xs">
                  <span className="text-slate-600">{w.label}</span>
                  <input
                    type="range"
                    min="0.05"
                    max="1"
                    step="0.05"
                    value={weights[w.key]}
                    onChange={(e) => setWeights({ ...weights, [w.key]: Number(e.target.value) })}
                    className="w-28 accent-navy-900"
                  />
                  <span className="w-8 text-right font-semibold">{weights[w.key].toFixed(2)}</span>
                </div>
              ))}
            </div>

            <button
              type="button"
              onClick={handleRecommend}
              disabled={recLoading}
              className="w-full inline-flex items-center justify-center gap-2 py-2.5 px-4 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-xs font-semibold"
            >
              <FlaskConical className="w-4 h-4" />
              {recLoading ? "Computing TSS..." : "Recommend Next Lab Test"}
            </button>

            {recError && (
              <div className="flex items-start gap-2 p-2.5 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{recError}</span>
              </div>
            )}
          </div>

          {/* Ranked Output */}
          <div className="lg:col-span-8 space-y-6">
            {recResult ? (
              <div className="section-card p-6 space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="text-xs text-slate-500 font-semibold uppercase">System Decision</div>
                    <div className="text-base font-bold text-navy-900 mt-0.5">{recResult.message}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-xs text-slate-500">Initial CBR / SRI</div>
                    <div className="text-sm font-bold text-navy-900">
                      {recResult.current_cbr?.toFixed(2)}% · SRI {recResult.current_sri?.toFixed(1)}
                    </div>
                  </div>
                </div>

                {recResult.recommended_test && (
                  <div className="p-4 rounded-xl bg-teal-50 border border-teal-200 flex items-start gap-3">
                    <CheckCircle2 className="w-5 h-5 text-teal-700 shrink-0 mt-0.5" />
                    <div className="text-xs text-slate-700 space-y-1">
                      <div className="font-bold text-navy-900 text-sm">
                        Top Recommended Test: {recResult.recommended_test.test_name} (TSS: {recResult.recommended_test.tss})
                      </div>
                      <p>
                        Expected simulated uncertainty reduction of{" "}
                        <strong>{recResult.recommended_test.expected_delta_u} CBR units</strong> with estimated
                        duration of <strong>{recResult.recommended_test.time_hr} hrs</strong>.
                      </p>
                    </div>
                  </div>
                )}

                {recResult.candidate_rankings?.length > 0 && (
                  <div className="overflow-x-auto">
                    <table className="w-full text-xs text-left">
                      <thead className="bg-slate-50 text-slate-600 uppercase">
                        <tr>
                          <th className="px-3 py-2">Rank</th>
                          <th className="px-3 py-2">Laboratory Test</th>
                          <th className="px-3 py-2 text-right">Sim. ΔU Reduction</th>
                          <th className="px-3 py-2 text-right">Est. Cost (1–5)</th>
                          <th className="px-3 py-2 text-right">Est. Time (hr)</th>
                          <th className="px-3 py-2 text-right">Effort (1–5)</th>
                          <th className="px-3 py-2 text-right">TSS Score</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {recResult.candidate_rankings.map((c, idx) => (
                          <tr key={c.test_key} className={idx === 0 ? "bg-teal-50/60 font-semibold" : ""}>
                            <td className="px-3 py-2">#{idx + 1}</td>
                            <td className="px-3 py-2 text-navy-900">{c.test_name}</td>
                            <td className="px-3 py-2 text-right">{c.expected_delta_u}</td>
                            <td className="px-3 py-2 text-right">{c.cost_rating}</td>
                            <td className="px-3 py-2 text-right">{c.time_hr}</td>
                            <td className="px-3 py-2 text-right">{c.effort_rating}</td>
                            <td className="px-3 py-2 text-right text-teal-700">{c.tss}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}

                {recResult.unsupported_tests && (
                  <div className="text-[11px] text-slate-500 bg-slate-50 p-3 rounded-lg border border-slate-200 space-y-1">
                    <div className="font-semibold text-slate-700">Additional Geotechnical Tests Status:</div>
                    {recResult.unsupported_tests.map((ut) => (
                      <div key={ut.test_name}>
                        • <strong>{ut.test_name}</strong>: {ut.reason}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ) : (
              <div className="section-card p-8 text-center text-sm text-slate-500">
                Click <strong>Recommend Next Lab Test</strong> to compute dynamic TSS rankings from the Python backend.
              </div>
            )}

            {/* Closed-Loop Prediction Update */}
            <div className="section-card p-6 space-y-5">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <h3 className="text-base font-bold text-navy-900 flex items-center gap-2">
                    <RefreshCw className="w-4 h-4 text-teal-600" />
                    Closed-Loop Prediction Update (Conditioning on New Lab Inputs)
                  </h3>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Enter newly measured properties for previously missing tests to update the prediction (does not retrain model weights).
                  </p>
                </div>
                <button
                  type="button"
                  onClick={handleClosedLoopUpdate}
                  disabled={updateLoading}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold shrink-0"
                >
                  {updateLoading ? "Updating..." : "Recalculate Prediction"}
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                {!testsKnown.sieve && (
                  <>
                    <div>
                      <label className="block text-slate-600 mb-1">New Gravel (%)</label>
                      <input type="number" value={newMeas.gravel_pct} onChange={(e) => setNewMeas({ ...newMeas, gravel_pct: e.target.value })} className="w-full border border-slate-300 rounded px-2 py-1.5" />
                    </div>
                    <div>
                      <label className="block text-slate-600 mb-1">New Sand (%)</label>
                      <input type="number" value={newMeas.sand_pct} onChange={(e) => setNewMeas({ ...newMeas, sand_pct: e.target.value })} className="w-full border border-slate-300 rounded px-2 py-1.5" />
                    </div>
                    <div>
                      <label className="block text-slate-600 mb-1">New Fines (%)</label>
                      <input type="number" value={newMeas.fines_pct} onChange={(e) => setNewMeas({ ...newMeas, fines_pct: e.target.value })} className="w-full border border-slate-300 rounded px-2 py-1.5" />
                    </div>
                  </>
                )}
                {!testsKnown.atterberg && (
                  <>
                    <div>
                      <label className="block text-slate-600 mb-1">New LL (%)</label>
                      <input type="number" value={newMeas.LL} onChange={(e) => setNewMeas({ ...newMeas, LL: e.target.value })} className="w-full border border-slate-300 rounded px-2 py-1.5" />
                    </div>
                    <div>
                      <label className="block text-slate-600 mb-1">New PL (%)</label>
                      <input type="number" value={newMeas.PL} onChange={(e) => setNewMeas({ ...newMeas, PL: e.target.value })} className="w-full border border-slate-300 rounded px-2 py-1.5" />
                    </div>
                  </>
                )}
                {!testsKnown.proctor && (
                  <>
                    <div>
                      <label className="block text-slate-600 mb-1">New MDD (g/cm³)</label>
                      <input type="number" step="0.01" value={newMeas.MDD} onChange={(e) => setNewMeas({ ...newMeas, MDD: e.target.value })} className="w-full border border-slate-300 rounded px-2 py-1.5" />
                    </div>
                    <div>
                      <label className="block text-slate-600 mb-1">New OMC (%)</label>
                      <input type="number" step="0.2" value={newMeas.OMC} onChange={(e) => setNewMeas({ ...newMeas, OMC: e.target.value })} className="w-full border border-slate-300 rounded px-2 py-1.5" />
                    </div>
                  </>
                )}
              </div>

              {updateResult && (
                <div className="overflow-x-auto border-t border-slate-100 pt-4">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 text-slate-600 uppercase">
                      <tr>
                        <th className="px-3 py-2">Metric</th>
                        <th className="px-3 py-2 text-right">Before Lab Test</th>
                        <th className="px-3 py-2 text-right">After Lab Test</th>
                        <th className="px-3 py-2 text-right">Change</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200">
                      <tr>
                        <td className="px-3 py-2 font-medium text-navy-900">Predicted CBR (%)</td>
                        <td className="px-3 py-2 text-right">{updateResult.before.predicted_cbr}%</td>
                        <td className="px-3 py-2 text-right font-bold">{updateResult.after.predicted_cbr}%</td>
                        <td className="px-3 py-2 text-right">{updateResult.comparison.delta_cbr > 0 ? `+${updateResult.comparison.delta_cbr}` : updateResult.comparison.delta_cbr}%</td>
                      </tr>
                      <tr>
                        <td className="px-3 py-2 font-medium text-navy-900">90% Interval Width</td>
                        <td className="px-3 py-2 text-right">{updateResult.before.interval_width}%</td>
                        <td className="px-3 py-2 text-right font-bold">{updateResult.after.interval_width}%</td>
                        <td className="px-3 py-2 text-right text-teal-700 font-semibold">
                          {updateResult.comparison.delta_interval_width}% ({updateResult.comparison.uncertainty_reduction_pct}% reduction)
                        </td>
                      </tr>
                      <tr>
                        <td className="px-3 py-2 font-medium text-navy-900">Soil Reliability Index</td>
                        <td className="px-3 py-2 text-right">{updateResult.before.sri}</td>
                        <td className="px-3 py-2 text-right font-bold">{updateResult.after.sri}</td>
                        <td className="px-3 py-2 text-right text-teal-700 font-semibold">
                          {updateResult.comparison.delta_sri > 0 ? `+${updateResult.comparison.delta_sri}` : updateResult.comparison.delta_sri}
                        </td>
                      </tr>
                      <tr>
                        <td className="px-3 py-2 font-medium text-navy-900">Model Disagreement (Std)</td>
                        <td className="px-3 py-2 text-right">{updateResult.before.model_disagreement_std}</td>
                        <td className="px-3 py-2 text-right font-bold">{updateResult.after.model_disagreement_std}</td>
                        <td className="px-3 py-2 text-right">{updateResult.comparison.delta_disagreement}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
