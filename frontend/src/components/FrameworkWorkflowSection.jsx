import React from "react";
import { ArrowRight, RefreshCw } from "lucide-react";

const STAGES = [
  { step: "1", title: "Soil Properties", desc: "Grain-size, Atterberg limits, compaction & origin inputs (missing tests allowed)." },
  { step: "2", title: "Data Preprocessing", desc: "Median imputation, geotechnical ratios, domain-interaction features & scaling." },
  { step: "3", title: "ML Prediction", desc: "5 trained algorithms (MLR, RF, SVR, XGBoost, ANN) generate CBR estimates." },
  { step: "4", title: "Uncertainty Assessment", desc: "Conformal residual quantile + Mahalanobis domain penalty yield 90% PI." },
  { step: "5", title: "Soil Reliability Index", desc: "0–100 composite score from model agreement, sharpness & domain proximity." },
  { step: "6", title: "Minimum-Test Engine", desc: "Ranks missing lab tests by uncertainty reduction per unit cost, time & effort." },
  { step: "7", title: "Updated Prediction", desc: "New lab measurements condition the SFV to shrink uncertainty & raise SRI." },
];

export default function FrameworkWorkflowSection() {
  return (
    <section id="framework" className="py-16 bg-white border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
        <div className="max-w-3xl">
          <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
            Methodology Architecture
          </span>
          <h2 className="text-2xl sm:text-3xl font-bold text-navy-900 mt-1">
            How the Closed-Loop Framework Works
          </h2>
          <p className="text-slate-600 mt-2">
            Unlike conventional one-shot ML models that output an uncalibrated point value, this closed-loop
            architecture quantifies reliability and guides targeted laboratory testing.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-7 gap-3">
          {STAGES.map((s, idx) => (
            <div key={s.step} className="relative bg-slate-50 border border-slate-200 rounded-xl p-4 flex flex-col justify-between">
              <div>
                <div className="w-7 h-7 rounded-full bg-navy-900 text-white text-xs font-bold flex items-center justify-center">
                  {s.step}
                </div>
                <h3 className="text-sm font-bold text-navy-900 mt-3">{s.title}</h3>
                <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">{s.desc}</p>
              </div>
              {idx < STAGES.length - 1 && (
                <ArrowRight className="hidden lg:block w-4 h-4 text-teal-600 absolute -right-2.5 top-1/2 -translate-y-1/2 bg-white rounded-full" />
              )}
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-5 rounded-xl bg-slate-50 border border-slate-200">
            <h4 className="text-sm font-bold text-slate-700">Conventional CBR ML Model (Open-Loop)</h4>
            <p className="text-xs text-slate-600 mt-2 leading-relaxed">
              Requires a complete feature vector upfront, outputs a single deterministic CBR number, provides no warning when a sample is out-of-distribution, and offers no guidance on which missing lab test matters most.
            </p>
          </div>
          <div className="p-5 rounded-xl bg-teal-50 border border-teal-200">
            <h4 className="text-sm font-bold text-navy-900 flex items-center gap-2">
              <RefreshCw className="w-4 h-4 text-teal-700" />
              Proposed Closed-Loop Framework
            </h4>
            <p className="text-xs text-slate-700 mt-2 leading-relaxed">
              Accepts partial Soil Feature Vectors, outputs a 90% conformal prediction interval and Soil Reliability Index (SRI), ranks missing tests via the Test Selection Score (TSS), and updates predictions as new lab measurements arrive.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
