import React, { useState } from "react";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
  ScatterChart, Scatter, ZAxis, ReferenceLine, Legend,
} from "recharts";

export default function ModelPerformanceSection({ performance }) {
  const [evalScope, setEvalScope] = useState("experimental");

  if (!performance) {
    return (
      <section id="model-performance" className="py-16 bg-white border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-sm text-slate-500">
          Loading model performance benchmarks...
        </div>
      </section>
    );
  }

  const testMetrics =
    evalScope === "experimental"
      ? performance.experimental_test_metrics
      : performance.combined_test_metrics;

  const expPoints = (performance.actual_vs_predicted || []).filter((p) => p.origin === "Experimental");
  const synPoints = (performance.actual_vs_predicted || []).filter((p) => p.origin === "Synthetic").slice(0, 180);

  return (
    <section id="model-performance" className="py-16 bg-white border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div className="max-w-2xl">
            <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
              Empirical Benchmarking
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-navy-900 mt-1">
              Model Performance &amp; Generalization Analysis
            </h2>
            <p className="text-slate-600 text-sm mt-1">
              All metrics are computed directly from the trained Python models. Independent experimental
              lateritic evaluation is separated from combined synthetic-plus-experimental evaluation.
            </p>
          </div>

          <div className="inline-flex rounded-lg border border-slate-300 bg-slate-50 p-1">
            <button
              type="button"
              onClick={() => setEvalScope("experimental")}
              className={`px-3 py-1.5 rounded-md text-xs font-semibold ${
                evalScope === "experimental" ? "bg-navy-900 text-white" : "text-slate-600"
              }`}
            >
              Experimental Test (ASTM D1883)
            </button>
            <button
              type="button"
              onClick={() => setEvalScope("combined")}
              className={`px-3 py-1.5 rounded-md text-xs font-semibold ${
                evalScope === "combined" ? "bg-navy-900 text-white" : "text-slate-600"
              }`}
            >
              Combined Test (Exp + Synthetic)
            </button>
          </div>
        </div>

        {/* Conformal Summary Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
            <div className="text-xs text-slate-500">Selected Primary Model</div>
            <div className="text-sm font-bold text-navy-900 mt-1">{performance.primary_model}</div>
          </div>
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
            <div className="text-xs text-slate-500">Empirical 90% Coverage</div>
            <div className="text-2xl font-bold text-teal-700 mt-0.5">
              {performance.uncertainty_calibration.empirical_coverage_pct}%
            </div>
          </div>
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
            <div className="text-xs text-slate-500">Mean Interval Width (MPIW)</div>
            <div className="text-2xl font-bold text-navy-900 mt-0.5">
              {performance.uncertainty_calibration.mean_prediction_interval_width}
            </div>
          </div>
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
            <div className="text-xs text-slate-500">Conformal Quantiles (Exp / Syn)</div>
            <div className="text-sm font-bold text-navy-900 mt-1">
              ±{performance.uncertainty_calibration.conformal_quantile_experimental} / ±
              {performance.uncertainty_calibration.conformal_quantile_synthetic}
            </div>
          </div>
        </div>

        {/* Held-out Test Table & Bar Chart */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-6 section-card p-5 space-y-3">
            <h3 className="text-sm font-bold text-navy-900">
              Held-Out Test Metrics ({evalScope === "experimental" ? "Experimental Only" : "Combined"})
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-600 uppercase">
                  <tr>
                    <th className="px-3 py-2">Algorithm</th>
                    <th className="px-3 py-2 text-right">R²</th>
                    <th className="px-3 py-2 text-right">RMSE</th>
                    <th className="px-3 py-2 text-right">MAE</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {testMetrics.map((m) => (
                    <tr key={m.model}>
                      <td className="px-3 py-2 font-medium text-navy-900">{m.model}</td>
                      <td className="px-3 py-2 text-right font-semibold">{m.R2}</td>
                      <td className="px-3 py-2 text-right">{m.RMSE}</td>
                      <td className="px-3 py-2 text-right">{m.MAE}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <h3 className="text-sm font-bold text-navy-900 pt-3">
              5-Fold Stratified Cross-Validation (Full 3,149 Samples)
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-600 uppercase">
                  <tr>
                    <th className="px-3 py-2">Algorithm</th>
                    <th className="px-3 py-2 text-right">R² (Mean ± Std)</th>
                    <th className="px-3 py-2 text-right">RMSE</th>
                    <th className="px-3 py-2 text-right">MAE</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {performance.cross_validation_5fold.map((m) => (
                    <tr key={m.model}>
                      <td className="px-3 py-2 font-medium text-navy-900">{m.model}</td>
                      <td className="px-3 py-2 text-right">
                        {m.r2_mean} ± {m.r2_std}
                      </td>
                      <td className="px-3 py-2 text-right">{m.rmse_mean}</td>
                      <td className="px-3 py-2 text-right">{m.mae_mean}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="lg:col-span-6 section-card p-5">
            <h3 className="text-sm font-bold text-navy-900 mb-3">
              Model R² Comparison ({evalScope === "experimental" ? "Experimental Test" : "Combined Test"})
            </h3>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={testMetrics} margin={{ top: 10, right: 16, left: 0, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis
                    dataKey="model"
                    tick={{ fontSize: 10, fill: "#475569" }}
                    tickFormatter={(v) => v.split("(")[1]?.replace(")", "") || v}
                  />
                  <YAxis domain={[0, 1]} tick={{ fontSize: 11, fill: "#475569" }} />
                  <Tooltip />
                  <Bar dataKey="R2" fill="#0F294A" radius={[6, 6, 0, 0]} name="R² Score" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Actual vs Predicted & Residuals */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="section-card p-5">
            <h3 className="text-sm font-bold text-navy-900 mb-3">
              Actual vs. Predicted Soaked CBR ({performance.primary_model})
            </h3>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <ScatterChart margin={{ top: 10, right: 16, bottom: 10, left: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis type="number" dataKey="actual" name="Actual CBR" unit="%" tick={{ fontSize: 11 }} />
                  <YAxis type="number" dataKey="predicted" name="Predicted CBR" unit="%" tick={{ fontSize: 11 }} />
                  <ZAxis range={[35, 35]} />
                  <Tooltip cursor={{ strokeDasharray: "3 3" }} />
                  <Legend />
                  <ReferenceLine segment={[{ x: 0, y: 0 }, { x: 95, y: 95 }]} stroke="#94A3B8" strokeDasharray="4 4" />
                  <Scatter name="Synthetic Test" data={synPoints} fill="#2563EB" fillOpacity={0.55} />
                  <Scatter name="Experimental Test" data={expPoints} fill="#0D9488" />
                </ScatterChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="section-card p-5">
            <h3 className="text-sm font-bold text-navy-900 mb-3">Residual Error Distribution (Actual − Predicted)</h3>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={performance.residual_distribution} margin={{ top: 10, right: 16, left: 0, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="bin" tick={{ fontSize: 9 }} angle={-25} textAnchor="end" height={50} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#0D9488" radius={[4, 4, 0, 0]} name="Test Samples" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Feature Importance & Regional Performance */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="section-card p-5">
            <h3 className="text-sm font-bold text-navy-900 mb-3">
              Top Feature Importances (Random Forest, %)
            </h3>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={performance.feature_importance}
                  layout="vertical"
                  margin={{ top: 5, right: 20, left: 40, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis type="number" unit="%" tick={{ fontSize: 11 }} />
                  <YAxis type="category" dataKey="feature" tick={{ fontSize: 10 }} width={110} />
                  <Tooltip formatter={(v) => [`${v}%`, "Importance"]} />
                  <Bar dataKey="importance" fill="#1E4E86" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="section-card p-5">
            <h3 className="text-sm font-bold text-navy-900 mb-3">
              Regional Held-Out Test Performance
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-600 uppercase">
                  <tr>
                    <th className="px-3 py-2">Region</th>
                    <th className="px-3 py-2 text-right">Test N</th>
                    <th className="px-3 py-2 text-right">R²</th>
                    <th className="px-3 py-2 text-right">RMSE</th>
                    <th className="px-3 py-2 text-right">MAE</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {performance.regional_performance.map((r) => (
                    <tr key={r.region}>
                      <td className="px-3 py-2 font-medium text-navy-900">{r.region}</td>
                      <td className="px-3 py-2 text-right">{r.n_samples}</td>
                      <td className="px-3 py-2 text-right">{r.r2}</td>
                      <td className="px-3 py-2 text-right">{r.rmse}</td>
                      <td className="px-3 py-2 text-right">{r.mae}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
