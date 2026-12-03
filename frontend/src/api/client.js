const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (err.detail) {
        message = Array.isArray(err.detail)
          ? err.detail.map((d) => d.msg).join("; ")
          : String(err.detail);
      }
    } catch (_) {}
    throw new Error(message);
  }
  return res.json();
}

export const api = {
  health: () => request("/api/health"),
  datasetSummary: () => request("/api/dataset-summary"),
  datasetRecords: (params) => {
    const qs = new URLSearchParams(params).toString();
    return request(`/api/dataset-records?${qs}`);
  },
  datasetDownloadUrl: `${API_BASE}/api/dataset-download`,
  modelPerformance: () => request("/api/model-performance"),
  predict: (payload) =>
    request("/api/predict", { method: "POST", body: JSON.stringify(payload) }),
  reliability: (payload) =>
    request("/api/reliability", { method: "POST", body: JSON.stringify(payload) }),
  recommendTest: (payload) =>
    request("/api/recommend-test", { method: "POST", body: JSON.stringify(payload) }),
  updatePrediction: (payload) =>
    request("/api/update-prediction", { method: "POST", body: JSON.stringify(payload) }),
};
