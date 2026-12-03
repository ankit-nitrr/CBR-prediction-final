import React from "react";
import { ShieldAlert, Gauge, Info } from "lucide-react";

export default function UncertaintyAndSRISection({ prediction }) {
  const sri = prediction?.sri ?? 0;
  const breakdown = prediction?.sri_breakdown;

  return (
    <section id="reliability-analysis" className="py-16 bg-white border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
        <div className="max-w-3xl">
          <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
            Phase IX · Uncertainty &amp; Reliability
          </span>
          <h2 className="text-2xl sm:text-3xl font-bold text-navy-900 mt-1">
            Conformal Uncertainty &amp; Soil Reliability Index (SRI)
          </h2>
          <p className="text-slate-600 mt-2 text-sm leading-relaxed">
            Every CBR estimate is paired with a calibrated 90% conformal prediction interval and a
            composite Soil Reliability Index (0–100) derived from ensemble agreement, interval sharpness,
            and Mahalanobis proximity to the training domain.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Conformal Uncertainty Card */}
          <div className="lg:col-span-6 section-card p-6 space-y-4">
            <h3 className="text-lg font-bold text-navy-900">Conformal Prediction Interval</h3>
            {prediction ? (
              <>
                <div className="grid grid-cols-3 gap-3">
                  <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-[11px] text-slate-500">Predicted CBR</div>
                    <div className="text-xl font-bold text-navy-900">{prediction.predicted_cbr}%</div>
                  </div>
                  <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-[11px] text-slate-500">90% Interval</div>
                    <div className="text-base font-bold text-teal-700">
                      [{prediction.lower_bound_90}%, {prediction.upper_bound_90}%]
                    </div>
                  </div>
                  <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-[11px] text-slate-500">Width (PIW)</div>
                    <div className="text-xl font-bold text-navy-900">{prediction.interval_width}%</div>
                  </div>
                </div>

                <div className="text-xs text-slate-600 space-y-2 leading-relaxed">
                  <p>
                    <strong>Nominal Coverage ({prediction.nominal_coverage_pct}%):</strong> A conformal interval
                    provides a range of plausible soaked CBR values calibrated on held-out residuals rather
                    than guaranteeing an exact laboratory result.
                  </p>
                  <p>
                    <strong>Assumptions &amp; Limitations:</strong> Finite-sample conformal coverage assumes new
                    soils are exchangeable with the calibration population. For unfamiliar soil types or extreme
                    compaction states (high Mahalanobis distance = <strong>{prediction.domain_distance}</strong>),
                    the interval widens automatically and physical laboratory testing is advised.
                  </p>
                </div>
              </>
            ) : (
              <p className="text-sm text-slate-500">Run a prediction above to view conformal intervals.</p>
            )}
          </div>

          {/* Soil Reliability Index (SRI) Gauge & Breakdown */}
          <div className="lg:col-span-6 section-card p-6 space-y-5">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-bold text-navy-900 flex items-center gap-2">
                <Gauge className="w-5 h-5 text-teal-600" />
                Soil Reliability Index (0–100)
              </h3>
              {prediction && (
                <span className="text-2xl font-extrabold text-navy-900">{sri} / 100</span>
              )}
            </div>

            {prediction && breakdown ? (
              <>
                <div className="w-full bg-slate-100 h-4 rounded-full overflow-hidden border border-slate-200">
                  <div
                    className={`h-full transition-all duration-500 ${
                      sri >= 75 ? "bg-emerald-600" : sri >= 55 ? "bg-amber-500" : "bg-rose-600"
                    }`}
                    style={{ width: `${Math.min(100, Math.max(0, sri))}%` }}
                  />
                </div>
                <div className="flex justify-between text-[11px] text-slate-500">
                  <span>0 (Low &lt; 55)</span>
                  <span>55 (Moderate)</span>
                  <span>75 (High ≥ 75)</span>
                  <span>100</span>
                </div>

                <div className="space-y-3 pt-1">
                  {[
                    {
                      label: "Model Agreement (Weight 35%)",
                      score: breakdown.agreement_score,
                    },
                    {
                      label: "Prediction Interval Sharpness (Weight 40%)",
                      score: breakdown.interval_sharpness_score,
                    },
                    {
                      label: "Input-Domain Proximity (Weight 25%)",
                      score: breakdown.domain_proximity_score,
                    },
                  ].map((c) => (
                    <div key={c.label} className="space-y-1">
                      <div className="flex justify-between text-xs font-medium text-slate-700">
                        <span>{c.label}</span>
                        <span>{c.score} / 100</span>
                      </div>
                      <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                        <div className="h-full bg-navy-800 rounded-full" style={{ width: `${c.score}%` }} />
                      </div>
                    </div>
                  ))}
                </div>

                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-600 flex items-start gap-2">
                  {sri < 75 ? (
                    <ShieldAlert className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                  ) : (
                    <Info className="w-4 h-4 text-teal-600 shrink-0 mt-0.5" />
                  )}
                  <span>
                    SRI is a heuristic reliability indicator, <strong>not</strong> a calibrated probability,
                    and a high score does not guarantee engineering safety without standard design checks.
                  </span>
                </div>
              </>
            ) : (
              <p className="text-sm text-slate-500">Run a prediction above to inspect the SRI breakdown.</p>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
