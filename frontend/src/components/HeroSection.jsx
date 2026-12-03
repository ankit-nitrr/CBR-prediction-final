import React from "react";
import { ArrowRight, BookOpen, Database, MapPin, Cpu, ShieldCheck } from "lucide-react";

export default function HeroSection({ datasetSummary }) {
  const totalObs = datasetSummary?.total_observations ?? "—";
  const expObs = datasetSummary?.experimental_observations ?? "—";
  const synObs = datasetSummary?.synthetic_observations ?? "—";
  const regions = datasetSummary?.regions_represented ?? "—";
  const mlCount = datasetSummary?.ml_algorithms_count ?? 5;
  const confPct = datasetSummary?.nominal_confidence_level_pct ?? 90;

  return (
    <section id="home" className="bg-white border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14 lg:py-20">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-7 space-y-6">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-navy-50 border border-navy-100 text-navy-900 text-xs font-semibold">
              <span>Intelligent CBR Prediction and Geotechnical Reliability Assessment of Indian Soils</span>
            </div>

            <h1 className="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-navy-900 tracking-tight leading-tight">
              Predict Soil Strength. Reduce Testing. Improve Engineering Decisions.
            </h1>

            <p className="text-base sm:text-lg text-slate-600 leading-relaxed max-w-2xl">
              A Closed-Loop Machine Learning Framework with Conformal Uncertainty and Minimum-Test Verification
              for predicting the California Bearing Ratio of Indian subgrade soils, assessing prediction
              uncertainty, and recommending additional laboratory tests when required.
            </p>

            <div className="flex flex-wrap items-center gap-3 pt-1">
              <a
                href="#prediction-tool"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-sm font-semibold shadow-sm transition-colors"
              >
                Predict CBR
                <ArrowRight className="w-4 h-4" />
              </a>
              <a
                href="#framework"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-lg bg-slate-100 hover:bg-slate-200 text-navy-900 text-sm font-semibold transition-colors"
              >
                <BookOpen className="w-4 h-4" />
                Explore the Methodology
              </a>
            </div>
          </div>

          {/* Engineering SVG Illustration: Pavement Cross-Section & CBR Apparatus */}
          <div className="lg:col-span-5">
            <div className="bg-slate-50 border border-slate-200 rounded-xl p-5 shadow-sm">
              <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3">
                Pavement Subgrade &amp; CBR Penetration Schematic
              </div>
              <svg viewBox="0 0 420 260" className="w-full h-auto" role="img" aria-label="Pavement cross-section and CBR plunger schematic">
                {/* CBR Plunger */}
                <rect x="195" y="10" width="30" height="44" rx="2" fill="#0F294A" />
                <line x1="210" y1="2" x2="210" y2="10" stroke="#0F294A" strokeWidth="3" />
                <polygon points="210,64 202,52 218,52" fill="#0D9488" />
                <text x="234" y="34" fontSize="11" fill="#0F294A" fontWeight="600">Standard Plunger</text>
                <text x="234" y="48" fontSize="10" fill="#475569">50 mm Ø · 1.25 mm/min</text>

                {/* Pavement Layers */}
                <rect x="30" y="72" width="360" height="32" rx="3" fill="#334155" />
                <text x="45" y="92" fontSize="11" fill="#FFFFFF" fontWeight="600">Bituminous Surface Course</text>

                <rect x="30" y="108" width="360" height="36" rx="3" fill="#64748B" />
                <text x="45" y="130" fontSize="11" fill="#FFFFFF" fontWeight="600">Granular Base Course (WMM)</text>

                <rect x="30" y="148" width="360" height="38" rx="3" fill="#94A3B8" />
                <text x="45" y="171" fontSize="11" fill="#0F172A" fontWeight="600">Granular Sub-Base (GSB)</text>

                <rect x="30" y="190" width="360" height="58" rx="3" fill="#D97706" fillOpacity="0.22" stroke="#B45309" strokeWidth="1.2" />
                <text x="45" y="216" fontSize="12" fill="#78350F" fontWeight="700">Compacted Subgrade Soil (CBR Target Layer)</text>
                <text x="45" y="234" fontSize="10" fill="#92400E">Thickness design governed by 96-hr Soaked CBR (IRC:37)</text>
              </svg>
            </div>
          </div>
        </div>

        {/* Dynamic Project Statistics */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-12">
          <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
              <Database className="w-4 h-4 text-teal-600" />
              Total Soil Observations
            </div>
            <div className="text-2xl font-bold text-navy-900 mt-1">{totalObs}</div>
            <div className="text-xs text-slate-500 mt-1">
              {expObs} Experimental + {synObs} Synthetic
            </div>
          </div>

          <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
              <MapPin className="w-4 h-4 text-teal-600" />
              Geographical Regions
            </div>
            <div className="text-2xl font-bold text-navy-900 mt-1">{regions}</div>
            <div className="text-xs text-slate-500 mt-1">Indian &amp; Tropical Subgrades</div>
          </div>

          <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
              <Cpu className="w-4 h-4 text-teal-600" />
              Implemented ML Models
            </div>
            <div className="text-2xl font-bold text-navy-900 mt-1">{mlCount}</div>
            <div className="text-xs text-slate-500 mt-1">MLR, RF, SVR, XGBoost, ANN</div>
          </div>

          <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-slate-500">
              <ShieldCheck className="w-4 h-4 text-teal-600" />
              Nominal Confidence Level
            </div>
            <div className="text-2xl font-bold text-navy-900 mt-1">{confPct}%</div>
            <div className="text-xs text-slate-500 mt-1">Conformal Prediction Intervals</div>
          </div>
        </div>
      </div>
    </section>
  );
}
