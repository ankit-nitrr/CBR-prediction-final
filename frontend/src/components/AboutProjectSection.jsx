import React from "react";
import { GraduationCap, Building2, UserCheck } from "lucide-react";

export default function AboutProjectSection() {
  return (
    <section id="about-project" className="py-16 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div className="lg:col-span-5 section-card p-6 bg-navy-900 text-white border-navy-900 space-y-4">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 text-teal-100 text-xs font-semibold">
              <GraduationCap className="w-4 h-4" />
              B.Tech Final Year Project
            </div>
            <h2 className="text-xl font-bold leading-snug">
              Intelligent CBR Prediction and Geotechnical Reliability Assessment of Indian Soils
            </h2>
            <div className="space-y-2.5 text-sm text-slate-200 pt-2 border-t border-white/15">
              <div className="flex items-center gap-2">
                <UserCheck className="w-4 h-4 text-teal-400 shrink-0" />
                <span><strong>Developed by:</strong> Aditya Kumar Soni</span>
              </div>
              <div><strong>Roll Number:</strong> 23114007</div>
              <div><strong>Department:</strong> Department of Civil Engineering</div>
              <div className="flex items-center gap-2">
                <Building2 className="w-4 h-4 text-teal-400 shrink-0" />
                <span><strong>Institution:</strong> National Institute of Technology Raipur</span>
              </div>
            </div>
          </div>

          <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="section-card p-5">
              <h3 className="text-sm font-bold text-navy-900">Research Motivation</h3>
              <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                Conventional 96-hour soaked CBR testing is time-intensive and costly for long highway corridors. Existing ML correlations provide only point estimates without telling engineers when a prediction is unreliable or which lab test to run next.
              </p>
            </div>
            <div className="section-card p-5">
              <h3 className="text-sm font-bold text-navy-900">Research Objectives</h3>
              <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                Develop a multi-algorithm CBR prediction suite, wrap predictions in 90% conformal uncertainty intervals and a Soil Reliability Index (SRI), and optimize sequential lab testing via a Test Selection Score (TSS).
              </p>
            </div>
            <div className="section-card p-5">
              <h3 className="text-sm font-bold text-navy-900">Proposed Methodology &amp; Contributions</h3>
              <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                Combines 149 ASTM D1883-16 experimental lateritic specimens with 3,000 Indian regional soil records using domain-aware feature engineering, conformal prediction intervals, and virtual missing-variable TSS ranking.
              </p>
            </div>
            <div className="section-card p-5">
              <h3 className="text-sm font-bold text-navy-900">Practical Applications</h3>
              <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                Preliminary subgrade screening for IRC:37 flexible pavement design, prioritizing laboratory testing budgets on uncertain soil stretches, and academic geotechnical research.
              </p>
            </div>
            <div className="section-card p-5">
              <h3 className="text-sm font-bold text-navy-900">Current Limitations</h3>
              <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                3,000 of the 3,149 records are synthetic; Specific Gravity and Free Swell Index are not yet in the shared 8-feature SFV; stabilized soils (lime/cement) are outside the current training scope.
              </p>
            </div>
            <div className="section-card p-5">
              <h3 className="text-sm font-bold text-navy-900">Future Research Scope</h3>
              <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">
                Expanding genuine multi-state Indian laboratory datasets, incorporating compaction energy and swell parameters directly into the SFV, and validating closed-loop field trials.
              </p>
            </div>
          </div>
        </div>
      </div>

      <footer className="mt-16 border-t border-slate-200 pt-8 text-center text-xs text-slate-500">
        <p>
          Intelligent CBR Prediction and Geotechnical Reliability Assessment of Indian Soils · Aditya Kumar Soni (23114007) · Department of Civil Engineering, NIT Raipur
        </p>
      </footer>
    </section>
  );
}
