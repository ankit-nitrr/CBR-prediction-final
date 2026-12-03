import React, { useEffect, useState } from "react";
import { Download, Search, AlertTriangle } from "lucide-react";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
} from "recharts";
import { api } from "../api/client";

export default function DatasetSection({ summary }) {
  const [records, setRecords] = useState([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState("");
  const [origin, setOrigin] = useState("all");
  const [sortBy, setSortBy] = useState("CBR");
  const [sortDir, setSortDir] = useState("desc");
  const [page, setPage] = useState(1);

  useEffect(() => {
    let active = true;
    api
      .datasetRecords({ search, origin, sort_by: sortBy, sort_dir: sortDir, page, page_size: 10 })
      .then((res) => {
        if (active) {
          setRecords(res.records || []);
          setTotal(res.total || 0);
        }
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [search, origin, sortBy, sortDir, page]);

  const toggleSort = (col) => {
    if (sortBy === col) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortBy(col);
      setSortDir("desc");
    }
    setPage(1);
  };

  return (
    <section id="dataset" className="py-16 bg-slate-50 border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div className="max-w-2xl">
            <span className="text-xs font-bold uppercase tracking-wider text-teal-700">
              Geotechnical Database
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-navy-900 mt-1">
              Indian Soil CBR Master &amp; Experimental Dataset
            </h2>
            <p className="text-slate-600 text-sm mt-1">
              Combines genuine laboratory specimens (Nagaraju et al., 2023) with the 3,000-sample Indian Soil CBR Master dataset, with explicit origin labeling.
            </p>
          </div>
          <a
            href={api.datasetDownloadUrl}
            download
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-xs font-semibold shrink-0"
          >
            <Download className="w-4 h-4" />
            Download Combined CSV
          </a>
        </div>

        {summary && (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="section-card p-5">
                <div className="text-xs text-slate-500">Total Observations</div>
                <div className="text-3xl font-extrabold text-navy-900 mt-1">{summary.total_observations}</div>
                <div className="text-xs text-slate-500 mt-1">
                  CBR Range: {summary.cbr_stats.min}% – {summary.cbr_stats.max}%
                </div>
              </div>
              <div className="section-card p-5">
                <div className="text-xs text-slate-500">Genuine Experimental Observations</div>
                <div className="text-3xl font-extrabold text-teal-700 mt-1">{summary.experimental_observations}</div>
                <div className="text-xs text-slate-500 mt-1">ASTM D1883-16 Lateritic Subgrades</div>
              </div>
              <div className="section-card p-5">
                <div className="text-xs text-slate-500">Synthetic Observations</div>
                <div className="text-3xl font-extrabold text-navy-700 mt-1">{summary.synthetic_observations}</div>
                <div className="text-xs text-slate-500 mt-1">Indian_Soil_CBR_3000_Master (is_experimental = 0)</div>
              </div>
            </div>

            {/* Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="section-card p-5">
                <h3 className="text-sm font-bold text-navy-900 mb-3">Geographical Distribution</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={summary.regional_distribution} margin={{ top: 5, right: 15, left: 0, bottom: 30 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                      <XAxis dataKey="region" tick={{ fontSize: 10 }} angle={-18} textAnchor="end" height={55} />
                      <YAxis tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#0F294A" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div className="section-card p-5">
                <h3 className="text-sm font-bold text-navy-900 mb-3">Soil-Type Distribution (Top 12 Classes)</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={summary.soil_type_distribution} margin={{ top: 5, right: 15, left: 0, bottom: 35 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                      <XAxis dataKey="soil_domain" tick={{ fontSize: 9 }} tickFormatter={(v) => v.split(" ")[0]} angle={-20} textAnchor="end" height={50} />
                      <YAxis tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#0D9488" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            {/* Feature Descriptions & Limitations */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <div className="lg:col-span-7 section-card p-5">
                <h3 className="text-sm font-bold text-navy-900 mb-3">Model Input Feature Descriptions</h3>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs text-left">
                    <thead className="bg-slate-50 text-slate-600 uppercase">
                      <tr>
                        <th className="px-3 py-2">Feature</th>
                        <th className="px-3 py-2">Description</th>
                        <th className="px-3 py-2">Lab Test</th>
                        <th className="px-3 py-2">Unit</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200">
                      {summary.feature_descriptions.map((f) => (
                        <tr key={f.name}>
                          <td className="px-3 py-1.5 font-mono font-semibold text-navy-900">{f.name}</td>
                          <td className="px-3 py-1.5 text-slate-700">{f.label}</td>
                          <td className="px-3 py-1.5 text-slate-500">{f.test}</td>
                          <td className="px-3 py-1.5 text-slate-600">{f.unit}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="lg:col-span-5 section-card p-5 space-y-3">
                <h3 className="text-sm font-bold text-navy-900 flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 text-amber-600" />
                  Dataset Limitations &amp; Transparency
                </h3>
                <ul className="space-y-2 text-xs text-slate-600 leading-relaxed list-disc pl-4">
                  {summary.limitations.map((lim, i) => (
                    <li key={i}>{lim}</li>
                  ))}
                </ul>
              </div>
            </div>
          </>
        )}

        {/* Interactive Searchable Table */}
        <div className="section-card p-5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <h3 className="text-sm font-bold text-navy-900">Interactive Dataset Explorer ({total} matching rows)</h3>
            <div className="flex flex-wrap items-center gap-2">
              <div className="relative">
                <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  placeholder="Search ID, soil class, region..."
                  value={search}
                  onChange={(e) => {
                    setSearch(e.target.value);
                    setPage(1);
                  }}
                  className="pl-8 pr-3 py-1.5 text-xs border border-slate-300 rounded-lg"
                />
              </div>
              <select
                value={origin}
                onChange={(e) => {
                  setOrigin(e.target.value);
                  setPage(1);
                }}
                className="text-xs border border-slate-300 rounded-lg px-2.5 py-1.5 bg-white"
              >
                <option value="all">All Origins</option>
                <option value="experimental">Experimental Only (149)</option>
                <option value="synthetic">Synthetic Only (3,000)</option>
              </select>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 text-slate-600 uppercase">
                <tr>
                  <th className="px-3 py-2 cursor-pointer" onClick={() => toggleSort("S_No")}>ID</th>
                  <th className="px-3 py-2">Origin</th>
                  <th className="px-3 py-2">Soil Class</th>
                  <th className="px-3 py-2">Region</th>
                  <th className="px-3 py-2 text-right cursor-pointer" onClick={() => toggleSort("LL")}>LL</th>
                  <th className="px-3 py-2 text-right cursor-pointer" onClick={() => toggleSort("PI")}>PI</th>
                  <th className="px-3 py-2 text-right cursor-pointer" onClick={() => toggleSort("fines_pct")}>Fines</th>
                  <th className="px-3 py-2 text-right cursor-pointer" onClick={() => toggleSort("MDD")}>MDD</th>
                  <th className="px-3 py-2 text-right cursor-pointer" onClick={() => toggleSort("CBR")}>CBR (%)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {records.map((r, i) => (
                  <tr key={`${r.S_No}-${i}`}>
                    <td className="px-3 py-2 font-mono text-navy-900">{r.S_No}</td>
                    <td className="px-3 py-2">
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                          Number(r.is_experimental) === 1
                            ? "bg-teal-100 text-teal-800"
                            : "bg-slate-200 text-slate-700"
                        }`}
                      >
                        {Number(r.is_experimental) === 1 ? "Experimental" : "Synthetic"}
                      </span>
                    </td>
                    <td className="px-3 py-2">{r.soil_domain}</td>
                    <td className="px-3 py-2 text-slate-600">{r.geographical_region}</td>
                    <td className="px-3 py-2 text-right">{r.LL}</td>
                    <td className="px-3 py-2 text-right">{r.PI}</td>
                    <td className="px-3 py-2 text-right">{r.fines_pct}</td>
                    <td className="px-3 py-2 text-right">{r.MDD}</td>
                    <td className="px-3 py-2 text-right font-bold text-navy-900">{r.CBR}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center justify-between text-xs text-slate-600">
            <span>Page {page} of {Math.max(1, Math.ceil(total / 10))}</span>
            <div className="flex gap-2">
              <button
                type="button"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                className="px-3 py-1 rounded border border-slate-300 disabled:opacity-50"
              >
                Previous
              </button>
              <button
                type="button"
                disabled={page >= Math.ceil(total / 10)}
                onClick={() => setPage((p) => p + 1)}
                className="px-3 py-1 rounded border border-slate-300 disabled:opacity-50"
              >
                Next
              </button>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
