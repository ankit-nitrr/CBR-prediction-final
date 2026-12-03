import React, { useState } from "react";
import { Layers, Menu, X, ArrowRight } from "lucide-react";

const NAV_ITEMS = [
  { label: "Home", href: "#home" },
  { label: "About CBR", href: "#about-cbr" },
  { label: "Prediction Tool", href: "#prediction-tool" },
  { label: "Reliability Analysis", href: "#reliability-analysis" },
  { label: "Test Recommendation", href: "#test-recommendation" },
  { label: "Model Performance", href: "#model-performance" },
  { label: "Dataset", href: "#dataset" },
  { label: "About Project", href: "#about-project" },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 bg-white/95 backdrop-blur border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <a href="#home" className="flex items-center gap-2.5 shrink-0">
            <div className="w-9 h-9 rounded-lg bg-navy-900 text-white flex items-center justify-center">
              <Layers className="w-5 h-5" />
            </div>
            <div className="leading-tight">
              <div className="text-sm font-bold text-navy-900 tracking-tight">GeoCBR-ML</div>
              <div className="text-[11px] text-slate-500 hidden sm:block">
                NIT Raipur · Civil Engineering
              </div>
            </div>
          </a>

          <nav className="hidden lg:flex items-center gap-5">
            {NAV_ITEMS.map((item) => (
              <a
                key={item.href}
                href={item.href}
                className="text-xs font-medium text-slate-600 hover:text-navy-900 transition-colors whitespace-nowrap"
              >
                {item.label}
              </a>
            ))}
          </nav>

          <div className="flex items-center gap-2">
            <a
              href="#prediction-tool"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-xs font-semibold transition-colors shadow-sm"
            >
              Predict CBR
              <ArrowRight className="w-3.5 h-3.5" />
            </a>
            <button
              type="button"
              onClick={() => setOpen(!open)}
              className="lg:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
              aria-label="Toggle navigation"
            >
              {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>
      </div>

      {open && (
        <div className="lg:hidden border-t border-slate-200 bg-white px-4 py-3 space-y-1">
          {NAV_ITEMS.map((item) => (
            <a
              key={item.href}
              href={item.href}
              onClick={() => setOpen(false)}
              className="block px-3 py-2 rounded-md text-sm font-medium text-slate-700 hover:bg-slate-100 hover:text-navy-900"
            >
              {item.label}
            </a>
          ))}
        </div>
      )}
    </header>
  );
}
