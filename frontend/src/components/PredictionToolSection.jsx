import React, { useState } from "react";
import {
  Play, RotateCcw, Sparkles, Download, FileText, AlertCircle, CheckCircle2, Info,
} from "lucide-react";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell,
} from "recharts";
import { exportPredictionCSV, exportPredictionPDF } from "../utils/exportReport";

const EXAMPLE_PROFILES = {
  lateritic_gc: {
    label: "Lateritic Clayey Gravel (Experimental Domain)",
    data: {
      region: "Southern India",
      state: "Andhra Pradesh",
      soil_type: "Lateritic",
      soil_classification: "GC (Clayey Gravel)",
      compaction_method: "Heavy",
      is_experimental: 1.0,
      is_non_plastic: false,
      sieveAvailable: true,
      atterbergAvailable: true,
      proctorAvailable: true,
      gravel_pct: 42,
      sand_pct: 38,
      fines_pct: 20,
      LL: 35,
      PL: 20,
      PI: 15,
      MDD: 2.11,
      OMC: 8.3,
    },
  },
  alluvial_sc: {
    label: "Alluvial Clayey Sand (Indian Regional)",
    data: {
      region: "Northern India",
      state: "Uttar Pradesh",
      soil_type: "Alluvial",
      soil_classification: "SC (Clayey Sand)",
      compaction_method: "Heavy",
      is_experimental: 0.0,
      is_non_plastic: false,
      sieveAvailable: true,
      atterbergAvailable: true,
      proctorAvailable: true,
      gravel_pct: 3,
      sand_pct: 55,
      fines_pct: 42,
      LL: 28,
      PL: 18,
      PI: 10,
      MDD: 1.98,
      OMC: 11.4,
    },
  },
  nonplastic_sp: {
    label: "Desert Non-Plastic Sand (NP)",
    data: {
      region: "Western India",
      state: "Rajasthan",
      soil_type: "Desert sandy",
      soil_classification: "SP (Poorly Graded Sand)",
      compaction_method: "Light",
      is_experimental: 0.0,
      is_non_plastic: true,
      sieveAvailable: true,
      atterbergAvailable: true,
      proctorAvailable: true,
      gravel_pct: 2,
      sand_pct: 93,
      fines_pct: 5,
      LL: 0,
      PL: 0,
      PI: 0,
      MDD: 2.08,
      OMC: 7.8,
    },
  },
  partial_only: {
    label: "Partial Lab Data (Only Atterberg Known)",
    data: {
      region: "Central India",
      state: "Chhattisgarh",
      soil_type: "Black Cotton / Clayey",
      soil_classification: "CH (Fat Clay)",
      compaction_method: "Heavy",
      is_experimental: 0.0,
      is_non_plastic: false,
      sieveAvailable: false,
      atterbergAvailable: true,
      proctorAvailable: false,
      gravel_pct: 5,
      sand_pct: 25,
      fines_pct: 70,
      LL: 54,
      PL: 24,
      PI: 30,
      MDD: 1.72,
      OMC: 18.5,
    },
  },
};

export const INITIAL_SOIL_FORM = EXAMPLE_PROFILES.lateritic_gc.data;

export function buildApiPayload(form) {
  const pi = form.is_non_plastic
    ? 0
    : form.LL !== "" && form.PL !== ""
    ? Math.max(0, Number((Number(form.LL) - Number(form.PL)).toFixed(2)))
    : null;

  return {
    region: form.region,
    state: form.state,
    soil_type: form.soil_type,
    soil_classification: form.soil_classification,
    compaction_method: form.compaction_method,
    is_experimental: Number(form.is_experimental),
    is_non_plastic: Boolean(form.is_non_plastic),
    gravel_pct: form.sieveAvailable ? Number(form.gravel_pct) : null,
    sand_pct: form.sieveAvailable ? Number(form.sand_pct) : null,
    fines_pct: form.sieveAvailable ? Number(form.fines_pct) : null,
    LL: form.atterbergAvailable ? (form.is_non_plastic ? 0 : Number(form.LL)) : null,
    PL: form.atterbergAvailable ? (form.is_non_plastic ? 0 : Number(form.PL)) : null,
    PI: form.atterbergAvailable ? pi : null,
    MDD: form.proctorAvailable ? Number(form.MDD) : null,
    OMC: form.proctorAvailable ? Number(form.OMC) : null,
  };
}

function ParamTooltip({ text }) {
  return (
    <span className="group relative inline-flex items-center ml-1 cursor-help">
      <Info className="w-3.5 h-3.5 text-slate-400 hover:text-navy-900" />
      <span className="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity absolute bottom-full left-1/2 -translate-x-1/2 mb-1.5 w-52 p-2 rounded-md bg-navy-950 text-white text-[11px] leading-snug z-20 shadow-lg">
        {text}
      </span>
    </span>
  );
}

export default function PredictionToolSection({
  form,
  setForm,
  prediction,
  loading,
  error,
  onPredict,
}) {
  const [selectedExample, setSelectedExample] = useState("lateritic_gc");
  const [localError, setLocalError] = useState("");

  const grainTotal =
    Number(form.gravel_pct || 0) + Number(form.sand_pct || 0) + Number(form.fines_pct || 0);
  const computedPI = form.is_non_plastic
    ? 0
    : Math.max(0, Number((Number(form.LL || 0) - Number(form.PL || 0)).toFixed(2)));

  const handleGrainChange = (field, val) => {
    const num = Math.max(0, Math.min(100, Number(val)));
    setForm((prev) => ({ ...prev, [field]: num }));
  };

  const handleAutoBalanceGravel = () => {
    const rem = Math.max(0, Number((100 - Number(form.sand_pct) - Number(form.fines_pct)).toFixed(1)));
    setForm((prev) => ({ ...prev, gravel_pct: rem }));
  };

  const handleLoadExample = (key) => {
    setSelectedExample(key);
    setForm({ ...EXAMPLE_PROFILES[key].data });
    setLocalError("");
  };

  const handleReset = () => {
    setForm({ ...INITIAL_SOIL_FORM });
    setLocalError("");
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setLocalError("");
    if (form.sieveAvailable && Math.abs(grainTotal - 100) > 1.5) {
      setLocalError(
        `Grain-size fractions currently sum to ${grainTotal.toFixed(1)}%. Adjust values or click "Auto-balance Gravel" so they total 100%.`
      );
      return;
    }
    if (form.atterbergAvailable && !form.is_non_plastic && Number(form.LL) < Number(form.PL)) {
      setLocalError("Liquid Limit (LL) must be greater than or equal to Plastic Limit (PL).");
      return;
    }
    onPredict(form);
  };

  const badgeClass =
    prediction?.reliability_classification?.includes("HIGH")
      ? "bg-emerald-100 text-emerald-800 border-emerald-200"
      : prediction?.reliability_classification?.includes("MODERATE")
      ? "bg-amber-100 text-amber-800 border-amber-200"
      : "bg-rose-100 text-rose-800 border-rose-200";

  const payloadSnapshot = buildApiPayload(form);

  return (
    <section id="prediction-tool" className="py-16 bg-slate-50 border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
              Interactive ML Prediction Engine
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-navy-900 mt-1">
              Soaked CBR Prediction &amp; Multi-Model Evaluation
            </h2>
            <p className="text-slate-600 text-sm mt-1">
              Enter available laboratory index and compaction parameters. Mark unavailable tests without fabricating values.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              value={selectedExample}
              onChange={(e) => handleLoadExample(e.target.value)}
              className="text-xs font-medium bg-white border border-slate-300 rounded-lg px-3 py-2 text-slate-700 focus:outline-none focus:ring-2 focus:ring-navy-700"
              aria-label="Select example soil profile"
            >
              {Object.entries(EXAMPLE_PROFILES).map(([k, v]) => (
                <option key={k} value={k}>
                  Example: {v.label}
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={() => handleLoadExample(selectedExample)}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-slate-300 hover:bg-slate-100 text-xs font-semibold text-navy-900"
            >
              <Sparkles className="w-3.5 h-3.5 text-teal-600" />
              Load Example
            </button>
            <button
              type="button"
              onClick={handleReset}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-slate-300 hover:bg-slate-100 text-xs font-semibold text-slate-700"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              Reset
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* LEFT PANEL: SOIL INPUT PARAMETERS */}
          <form onSubmit={handleSubmit} className="lg:col-span-5 section-card p-6 space-y-6">
            {/* Geographical & Calibration Domain */}
            <div className="space-y-3">
              <h3 className="text-sm font-bold text-navy-900 border-b border-slate-100 pb-2">
                1. Geographical &amp; Calibration Domain
              </h3>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">Region</label>
                  <select
                    value={form.region}
                    onChange={(e) => setForm({ ...form, region: e.target.value })}
                    className="w-full text-xs border border-slate-300 rounded-lg px-2.5 py-2 bg-white"
                  >
                    {["Northern India", "Southern India", "Western India", "Eastern India", "Central India", "North-Eastern India"].map((r) => (
                      <option key={r} value={r}>{r}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">State</label>
                  <input
                    type="text"
                    value={form.state}
                    onChange={(e) => setForm({ ...form, state: e.target.value })}
                    className="w-full text-xs border border-slate-300 rounded-lg px-2.5 py-2"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">Soil Type</label>
                  <input
                    type="text"
                    value={form.soil_type}
                    onChange={(e) => setForm({ ...form, soil_type: e.target.value })}
                    className="w-full text-xs border border-slate-300 rounded-lg px-2.5 py-2"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">USCS / ISCS Class</label>
                  <select
                    value={form.soil_classification}
                    onChange={(e) => setForm({ ...form, soil_classification: e.target.value })}
                    className="w-full text-xs border border-slate-300 rounded-lg px-2.5 py-2 bg-white"
                  >
                    {[
                      "SC (Clayey Sand)", "GC (Clayey Gravel)", "CL (Lean Clay)", "CH (Fat Clay)",
                      "SM (Silty Sand)", "ML (Silt)", "SP (Poorly Graded Sand)", "GM (Silty Gravel)"
                    ].map((c) => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Calibration Regime
                  <ParamTooltip text="Select Experimental Lateritic for Nagaraju et al. ASTM D1883-16 laterites, or Indian Regional Master for general Indian subgrade soils." />
                </label>
                <div className="grid grid-cols-2 gap-2">
                  <button
                    type="button"
                    onClick={() => setForm({ ...form, is_experimental: 1.0 })}
                    className={`text-xs py-2 px-2.5 rounded-lg border font-medium ${
                      form.is_experimental === 1.0
                        ? "bg-navy-900 text-white border-navy-900"
                        : "bg-white text-slate-700 border-slate-300"
                    }`}
                  >
                    Experimental Lateritic
                  </button>
                  <button
                    type="button"
                    onClick={() => setForm({ ...form, is_experimental: 0.0 })}
                    className={`text-xs py-2 px-2.5 rounded-lg border font-medium ${
                      form.is_experimental === 0.0
                        ? "bg-navy-900 text-white border-navy-900"
                        : "bg-white text-slate-700 border-slate-300"
                    }`}
                  >
                    Indian Regional Master
                  </button>
                </div>
              </div>
            </div>

            {/* Grain Size */}
            <div className="space-y-3">
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <h3 className="text-sm font-bold text-navy-900">
                  2. Grain-Size Distribution (%)
                  <ParamTooltip text="Sieve analysis fractions (>4.75 mm Gravel, 0.075–4.75 mm Sand, <75 µm Fines). Must total 100%." />
                </h3>
                <label className="inline-flex items-center gap-1.5 text-xs text-slate-600 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={form.sieveAvailable}
                    onChange={(e) => setForm({ ...form, sieveAvailable: e.target.checked })}
                    className="rounded text-navy-900"
                  />
                  Test available
                </label>
              </div>
              {form.sieveAvailable ? (
                <div className="space-y-2.5">
                  {[
                    { key: "gravel_pct", label: "Gravel (%)" },
                    { key: "sand_pct", label: "Sand (%)" },
                    { key: "fines_pct", label: "Fines (<75 µm) (%)" },
                  ].map((item) => (
                    <div key={item.key} className="grid grid-cols-12 items-center gap-2">
                      <label className="col-span-4 text-xs text-slate-600">{item.label}</label>
                      <input
                        type="range"
                        min="0"
                        max="100"
                        step="0.5"
                        value={form[item.key]}
                        onChange={(e) => handleGrainChange(item.key, e.target.value)}
                        className="col-span-5 accent-navy-900"
                      />
                      <input
                        type="number"
                        min="0"
                        max="100"
                        step="0.5"
                        value={form[item.key]}
                        onChange={(e) => handleGrainChange(item.key, e.target.value)}
                        className="col-span-3 text-xs border border-slate-300 rounded-md px-2 py-1 text-right"
                      />
                    </div>
                  ))}
                  <div className="flex items-center justify-between text-xs pt-1">
                    <span
                      className={
                        Math.abs(grainTotal - 100) <= 1.5
                          ? "text-teal-700 font-semibold"
                          : "text-rose-600 font-semibold"
                      }
                    >
                      Total: {grainTotal.toFixed(1)}% (Target: 100%)
                    </span>
                    <button
                      type="button"
                      onClick={handleAutoBalanceGravel}
                      className="text-xs text-navy-700 hover:underline font-medium"
                    >
                      Auto-balance Gravel
                    </button>
                  </div>
                </div>
              ) : (
                <div className="text-xs text-slate-500 italic bg-slate-50 p-3 rounded-lg border border-dashed border-slate-300">
                  Sieve analysis marked unavailable — backend will impute median values and widen uncertainty accordingly.
                </div>
              )}
            </div>

            {/* Atterberg Limits */}
            <div className="space-y-3">
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <h3 className="text-sm font-bold text-navy-900">
                  3. Atterberg Limits (%)
                  <ParamTooltip text="Liquid Limit (LL), Plastic Limit (PL), and Plasticity Index (PI = LL - PL). Check Non-Plastic for clean sands/gravels." />
                </h3>
                <label className="inline-flex items-center gap-1.5 text-xs text-slate-600 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={form.atterbergAvailable}
                    onChange={(e) => setForm({ ...form, atterbergAvailable: e.target.checked })}
                    className="rounded text-navy-900"
                  />
                  Test available
                </label>
              </div>
              {form.atterbergAvailable ? (
                <div className="space-y-2.5">
                  <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={form.is_non_plastic}
                      onChange={(e) => setForm({ ...form, is_non_plastic: e.target.checked })}
                      className="rounded text-teal-600"
                    />
                    Non-Plastic Soil (NP — sets LL, PL, PI = 0%)
                  </label>
                  {!form.is_non_plastic && (
                    <>
                      <div className="grid grid-cols-2 gap-3">
                        <div>
                          <label className="block text-xs text-slate-600 mb-1">Liquid Limit, LL (%)</label>
                          <input
                            type="number"
                            min="0"
                            max="120"
                            step="0.5"
                            value={form.LL}
                            onChange={(e) => setForm({ ...form, LL: Number(e.target.value) })}
                            className="w-full text-xs border border-slate-300 rounded-md px-2.5 py-1.5"
                          />
                        </div>
                        <div>
                          <label className="block text-xs text-slate-600 mb-1">Plastic Limit, PL (%)</label>
                          <input
                            type="number"
                            min="0"
                            max="100"
                            step="0.5"
                            value={form.PL}
                            onChange={(e) => setForm({ ...form, PL: Number(e.target.value) })}
                            className="w-full text-xs border border-slate-300 rounded-md px-2.5 py-1.5"
                          />
                        </div>
                      </div>
                      <div className="text-xs text-slate-600">
                        Auto-calculated Plasticity Index (PI = LL − PL):{" "}
                        <strong className="text-navy-900">{computedPI.toFixed(1)}%</strong>
                      </div>
                    </>
                  )}
                </div>
              ) : (
                <div className="text-xs text-slate-500 italic bg-slate-50 p-3 rounded-lg border border-dashed border-slate-300">
                  Atterberg limits marked unavailable.
                </div>
              )}
            </div>

            {/* Compaction */}
            <div className="space-y-3">
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <h3 className="text-sm font-bold text-navy-900">
                  4. Compaction Characteristics
                  <ParamTooltip text="Maximum Dry Density (MDD) and Optimum Moisture Content (OMC) from Proctor compaction." />
                </h3>
                <label className="inline-flex items-center gap-1.5 text-xs text-slate-600 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={form.proctorAvailable}
                    onChange={(e) => setForm({ ...form, proctorAvailable: e.target.checked })}
                    className="rounded text-navy-900"
                  />
                  Test available
                </label>
              </div>
              {form.proctorAvailable ? (
                <div className="grid grid-cols-3 gap-3">
                  <div>
                    <label className="block text-xs text-slate-600 mb-1">MDD (g/cm³)</label>
                    <input
                      type="number"
                      min="1.1"
                      max="2.5"
                      step="0.01"
                      value={form.MDD}
                      onChange={(e) => setForm({ ...form, MDD: Number(e.target.value) })}
                      className="w-full text-xs border border-slate-300 rounded-md px-2.5 py-1.5"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-slate-600 mb-1">OMC (%)</label>
                    <input
                      type="number"
                      min="2"
                      max="45"
                      step="0.2"
                      value={form.OMC}
                      onChange={(e) => setForm({ ...form, OMC: Number(e.target.value) })}
                      className="w-full text-xs border border-slate-300 rounded-md px-2.5 py-1.5"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-slate-600 mb-1">Method</label>
                    <select
                      value={form.compaction_method}
                      onChange={(e) => setForm({ ...form, compaction_method: e.target.value })}
                      className="w-full text-xs border border-slate-300 rounded-md px-2 py-1.5 bg-white"
                    >
                      <option value="Heavy">Heavy</option>
                      <option value="Light">Light</option>
                    </select>
                  </div>
                </div>
              ) : (
                <div className="text-xs text-slate-500 italic bg-slate-50 p-3 rounded-lg border border-dashed border-slate-300">
                  Proctor compaction marked unavailable.
                </div>
              )}
            </div>

            {(localError || error) && (
              <div className="flex items-start gap-2 p-3 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800">
                <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
                <span>{localError || error}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full inline-flex items-center justify-center gap-2 py-3 px-4 rounded-lg bg-navy-900 hover:bg-navy-800 disabled:opacity-60 text-white text-sm font-semibold shadow-sm transition-colors"
            >
              <Play className="w-4 h-4" />
              {loading ? "Running Python ML Models..." : "Predict Soaked CBR"}
            </button>
          </form>

          {/* RIGHT PANEL: PREDICTION RESULTS & INDIVIDUAL MODELS */}
          <div className="lg:col-span-7 space-y-6">
            {prediction ? (
              <>
                <div className="section-card p-6 space-y-6">
                  <div className="flex flex-wrap items-start justify-between gap-4">
                    <div>
                      <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                        Predicted Soaked CBR ({prediction.primary_model})
                      </div>
                      <div className="flex items-baseline gap-2 mt-1">
                        <span className="text-4xl sm:text-5xl font-extrabold text-navy-900">
                          {prediction.predicted_cbr.toFixed(2)}%
                        </span>
                        <span className="text-xs text-slate-500">
                          90% PI: [{prediction.lower_bound_90.toFixed(2)}%, {prediction.upper_bound_90.toFixed(2)}%]
                        </span>
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => exportPredictionCSV(payloadSnapshot, prediction)}
                        className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-xs font-semibold text-slate-700"
                      >
                        <Download className="w-3.5 h-3.5" />
                        CSV
                      </button>
                      <button
                        type="button"
                        onClick={() => exportPredictionPDF(payloadSnapshot, prediction)}
                        className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-xs font-semibold text-slate-700"
                      >
                        <FileText className="w-3.5 h-3.5" />
                        PDF
                      </button>
                    </div>
                  </div>

                  {/* Horizontal Prediction Interval Visualization */}
                  <div className="space-y-2">
                    <div className="flex justify-between text-xs text-slate-600 font-medium">
                      <span>Lower 90% Bound: {prediction.lower_bound_90.toFixed(2)}%</span>
                      <span>Width: {prediction.interval_width.toFixed(2)} CBR units</span>
                      <span>Upper 90% Bound: {prediction.upper_bound_90.toFixed(2)}%</span>
                    </div>
                    <div className="relative h-5 bg-slate-100 rounded-full overflow-hidden border border-slate-200">
                      <div
                        className="absolute top-0 bottom-0 bg-teal-600/25 border-x-2 border-teal-700"
                        style={{
                          left: `${Math.min(100, Math.max(0, prediction.lower_bound_90))}%`,
                          width: `${Math.max(
                            2,
                            Math.min(100, prediction.upper_bound_90) -
                              Math.min(100, Math.max(0, prediction.lower_bound_90))
                          )}%`,
                        }}
                      />
                      <div
                        className="absolute top-0 bottom-0 w-1 bg-navy-900"
                        style={{ left: `${Math.min(99, Math.max(1, prediction.predicted_cbr))}%` }}
                        title={`Predicted CBR: ${prediction.predicted_cbr}%`}
                      />
                    </div>
                    <div className="flex justify-between text-[11px] text-slate-400">
                      <span>0%</span>
                      <span>25%</span>
                      <span>50%</span>
                      <span>75%</span>
                      <span>100%</span>
                    </div>
                  </div>

                  {/* Metrics Grid */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                      <div className="text-[11px] text-slate-500 font-medium">Soil Reliability Index</div>
                      <div className="text-lg font-bold text-navy-900 mt-0.5">{prediction.sri} / 100</div>
                    </div>
                    <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                      <div className="text-[11px] text-slate-500 font-medium">Model Disagreement</div>
                      <div className="text-lg font-bold text-navy-900 mt-0.5">
                        ±{prediction.model_disagreement_std.toFixed(2)}
                      </div>
                    </div>
                    <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                      <div className="text-[11px] text-slate-500 font-medium">Domain Distance</div>
                      <div className="text-lg font-bold text-navy-900 mt-0.5">{prediction.domain_distance}</div>
                    </div>
                    <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                      <div className="text-[11px] text-slate-500 font-medium">Interval Width</div>
                      <div className="text-lg font-bold text-navy-900 mt-0.5">{prediction.interval_width}%</div>
                    </div>
                  </div>

                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-2 border-t border-slate-100">
                    <span className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold border ${badgeClass}`}>
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      {prediction.reliability_classification}
                    </span>
                    <span className="text-xs text-slate-600">{prediction.domain_assessment}</span>
                  </div>
                </div>

                {/* Individual Model Predictions */}
                <div className="section-card p-6 space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="text-base font-bold text-navy-900">
                      Individual Algorithm Predictions (5 ML Models)
                    </h3>
                    <span className="text-xs text-teal-700 font-semibold">
                      Primary: {prediction.primary_model}
                    </span>
                  </div>

                  <div className="h-56 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={prediction.individual_models}
                        margin={{ top: 8, right: 16, left: 0, bottom: 8 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                        <XAxis
                          dataKey="model"
                          tick={{ fontSize: 10, fill: "#475569" }}
                          tickFormatter={(v) => v.split("(")[1]?.replace(")", "") || v}
                        />
                        <YAxis tick={{ fontSize: 11, fill: "#475569" }} unit="%" />
                        <Tooltip formatter={(val) => [`${val}%`, "Predicted CBR"]} />
                        <Bar dataKey="predicted_cbr" radius={[6, 6, 0, 0]}>
                          {prediction.individual_models.map((entry, idx) => (
                            <Cell
                              key={idx}
                              fill={entry.is_primary ? "#0D9488" : "#1E4E86"}
                            />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>

                  <div className="overflow-x-auto">
                    <table className="w-full text-xs text-left">
                      <thead className="bg-slate-50 text-slate-600 uppercase">
                        <tr>
                          <th className="px-4 py-2">Algorithm</th>
                          <th className="px-4 py-2 text-right">Predicted CBR (%)</th>
                          <th className="px-4 py-2 text-right">Role</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {prediction.individual_models.map((m) => (
                          <tr key={m.model} className={m.is_primary ? "bg-teal-50/60 font-semibold" : ""}>
                            <td className="px-4 py-2 text-navy-900">{m.model}</td>
                            <td className="px-4 py-2 text-right">{m.predicted_cbr.toFixed(2)}%</td>
                            <td className="px-4 py-2 text-right">
                              {m.is_primary ? (
                                <span className="text-teal-700">Selected Primary</span>
                              ) : (
                                <span className="text-slate-500">Ensemble Member</span>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              </>
            ) : (
              <div className="section-card p-10 text-center text-slate-500 text-sm">
                Click <strong>Predict Soaked CBR</strong> to run the trained Python ensemble.
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
