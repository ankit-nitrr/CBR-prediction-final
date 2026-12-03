import React from "react";
import { AlertTriangle, CheckCircle2, FlaskConical } from "lucide-react";

export default function AboutCBRSection() {
  return (
    <section id="about-cbr" className="py-16 bg-slate-50 border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
        <div className="max-w-3xl">
          <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
            Geotechnical Fundamentals
          </span>
          <h2 className="text-2xl sm:text-3xl font-bold text-navy-900 mt-1">
            What is California Bearing Ratio (CBR)?
          </h2>
          <p className="text-slate-600 mt-3 leading-relaxed">
            The California Bearing Ratio (CBR) is a standardized penetration test (IS 2720 Part 16 / ASTM D1883)
            used to evaluate the mechanical strength and bearing capacity of highway subgrades, sub-bases,
            and base course materials relative to a standard crushed-stone aggregate.
          </p>
        </div>

        {/* Formula + Apparatus Illustration */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
          <div className="lg:col-span-7 section-card p-6 flex flex-col justify-between space-y-5">
            <div>
              <h3 className="text-lg font-bold text-navy-900">Standard CBR Formula</h3>
              <div className="mt-3 p-4 rounded-lg bg-navy-50 border border-navy-100 text-center">
                <span className="text-base sm:text-lg font-bold text-navy-900 font-mono">
                  CBR (%) = (Measured Test Load / Standard Load) × 100
                </span>
                <p className="text-xs text-slate-600 mt-2">
                  Evaluated at 2.5 mm (Standard Load = 1,370 kg) and 5.0 mm (Standard Load = 2,055 kg) plunger penetration; the higher value is typically reported.
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
              <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
                <div className="font-semibold text-navy-900">Soaked vs. Unsoaked CBR</div>
                <p className="text-slate-600 text-xs mt-1 leading-relaxed">
                  <strong>Soaked CBR</strong> (96-hour immersion under surcharge) simulates worst-case monsoon saturation and governs flexible pavement design in India (IRC:37). <strong>Unsoaked CBR</strong> reflects dry/as-compacted strength.
                </p>
              </div>
              <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
                <div className="font-semibold text-navy-900">Pavement Thickness Link</div>
                <p className="text-slate-600 text-xs mt-1 leading-relaxed">
                  Lower subgrade CBR requires thicker granular sub-base and base layers to distribute traffic axle loads and prevent permanent rutting or fatigue cracking.
                </p>
              </div>
            </div>

            <div className="flex items-start gap-2.5 p-3.5 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-900">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-amber-700" />
              <span>
                <strong>Engineering Safeguard:</strong> Machine learning estimation accelerates preliminary route screening and test prioritization, but does <strong>not</strong> automatically replace mandatory laboratory CBR testing for final design sign-off.
              </span>
            </div>
          </div>

          <div className="lg:col-span-5 section-card p-6 flex flex-col justify-center">
            <div className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3">
              CBR Laboratory Apparatus (IS 2720 Part 16)
            </div>
            <svg viewBox="0 0 360 240" className="w-full h-auto" role="img" aria-label="CBR laboratory testing apparatus">
              {/* Frame */}
              <rect x="40" y="20" width="12" height="200" fill="#1E4E86" />
              <rect x="308" y="20" width="12" height="200" fill="#1E4E86" />
              <rect x="35" y="16" width="290" height="14" rx="2" fill="#0F294A" />
              <rect x="35" y="214" width="290" height="14" rx="2" fill="#0F294A" />

              {/* Proving Ring */}
              <circle cx="180" cy="60" r="24" fill="none" stroke="#0D9488" strokeWidth="4" />
              <text x="215" y="64" fontSize="10" fill="#0F294A" fontWeight="600">Proving Ring (Load)</text>

              {/* Plunger */}
              <rect x="171" y="84" width="18" height="44" fill="#334155" />
              <text x="196" y="106" fontSize="10" fill="#475569">50 mm Plunger</text>

              {/* Mould + Soil */}
              <rect x="120" y="128" width="120" height="72" fill="#D97706" fillOpacity="0.25" stroke="#0F294A" strokeWidth="2.5" />
              <rect x="128" y="130" width="38" height="8" fill="#64748B" />
              <rect x="194" y="130" width="38" height="8" fill="#64748B" />
              <text x="180" y="168" fontSize="11" fill="#78350F" fontWeight="700" textAnchor="middle">Compacted Soil</text>
              <text x="180" y="184" fontSize="9.5" fill="#92400E" textAnchor="middle">150 mm Ø × 175 mm Mould</text>
              <text x="250" y="140" fontSize="9.5" fill="#475569">Surcharge Weights</text>
            </svg>
          </div>
        </div>

        {/* Comparison Table */}
        <div className="section-card overflow-hidden">
          <div className="px-6 py-4 border-b border-slate-200 bg-white flex items-center gap-2">
            <FlaskConical className="w-4 h-4 text-teal-600" />
            <h3 className="text-base font-bold text-navy-900">
              Conventional Laboratory CBR Testing vs. ML-Assisted Estimation
            </h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-slate-50 text-slate-600 text-xs uppercase">
                <tr>
                  <th className="px-6 py-3">Criterion</th>
                  <th className="px-6 py-3">Conventional Lab CBR (IS 2720 / ASTM D1883)</th>
                  <th className="px-6 py-3">Closed-Loop ML Framework</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                <tr>
                  <td className="px-6 py-3 font-medium text-navy-900">Turnaround Time</td>
                  <td className="px-6 py-3 text-slate-600">5–7 days (compaction + 96-hr soaking + testing)</td>
                  <td className="px-6 py-3 text-slate-700">Seconds for screening; prioritizes only high-value lab tests</td>
                </tr>
                <tr>
                  <td className="px-6 py-3 font-medium text-navy-900">Uncertainty Handling</td>
                  <td className="px-6 py-3 text-slate-600">Single point measurement per specimen</td>
                  <td className="px-6 py-3 text-slate-700">90% Conformal Prediction Intervals + Soil Reliability Index</td>
                </tr>
                <tr>
                  <td className="px-6 py-3 font-medium text-navy-900">Incomplete Index Data</td>
                  <td className="px-6 py-3 text-slate-600">Requires full compaction &amp; soaking setup</td>
                  <td className="px-6 py-3 text-slate-700">Operates on partial SFV and recommends the next most informative test</td>
                </tr>
                <tr>
                  <td className="px-6 py-3 font-medium text-navy-900">Engineering Role</td>
                  <td className="px-6 py-3 text-slate-600">Mandatory benchmark for final pavement certification</td>
                  <td className="px-6 py-3 text-slate-700 flex items-center gap-1.5">
                    <CheckCircle2 className="w-4 h-4 text-teal-600 shrink-0" />
                    Decision-support &amp; test-optimization companion
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  );
}
