# Intelligent CBR Prediction and Geotechnical Reliability Assessment of Indian Soils

**A Closed-Loop Machine Learning Framework with Conformal Uncertainty and Minimum-Test Verification**

- **Developed by:** Aditya Kumar Soni (Roll No: `23114007`)
- **Department:** Civil Engineering, National Institute of Technology Raipur
- **Project Type:** B.Tech Final Year Project

---

## Architecture & Directory Structure

```text
├── backend/
│   ├── main.py                  # FastAPI REST API server
│   ├── ml_service.py            # ML pipeline wrapper reusing src/ & data/
│   └── schemas.py               # Pydantic request/response validation
├── frontend/
│   ├── package.json             # React 18, Vite, Tailwind CSS, Recharts, Lucide, jsPDF
│   ├── vite.config.js           # Dev proxy (/api -> http://127.0.0.1:8000)
│   ├── index.html
│   └── src/
│       ├── api/client.js        # REST API client
│       ├── utils/exportReport.js# CSV & PDF report exporters
│       └── components/          # Modular single-page sections
├── src/                         # Core Python ML, Conformal Uncertainty, TSS, Closed-Loop modules
├── data/
│   ├── soil_cbr_dataset.csv     # 149 experimental lateritic specimens (Nagaraju et al., 2023)
│   ├── merge_datasets.py        # Harmonizes experimental + Indian Master datasets
│   └── combined_soil_cbr_dataset.csv  # 3,149 unified records (is_experimental = 1 / 0)
├── Indian_Soil_CBR_3000_Master.csv    # 3,000 synthetic Indian regional soil records
├── run_experiments.py           # CLI benchmark & verification suite
└── requirements.txt             # Python dependencies
```

---

## Local Development Setup

### 1. Python Backend (FastAPI)

```powershell
pip install -r requirements.txt
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Verify the backend health endpoint at `http://127.0.0.1:8000/api/health` (interactive Swagger docs at `http://127.0.0.1:8000/docs`).

### 2. React Frontend (Vite + Tailwind CSS)

Ensure Node.js (LTS v18+ or v20+) is installed (`node --version` / `npm --version`), then:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. Vite proxies `/api/*` requests directly to `http://127.0.0.1:8000`.

---

## REST API Endpoints

- `GET /api/health` — Backend readiness, loaded models, primary model, and dataset row count.
- `GET /api/dataset-summary` — Observation counts (experimental vs. synthetic), regional & soil distributions, feature descriptions, and limitations.
- `GET /api/dataset-records` — Paginated, searchable, filterable, and sortable dataset explorer.
- `GET /api/dataset-download` — Downloadable combined CSV (`combined_soil_cbr_dataset.csv`).
- `GET /api/model-performance` — 5-fold CV, held-out experimental vs. combined metrics, conformal coverage/MPIW, residuals, feature importances, and regional metrics.
- `POST /api/predict` — Real ML ensemble predictions (MLR, RF, SVR, XGBoost, ANN), 90% conformal interval, SRI, and domain assessment.
- `POST /api/reliability` — Detailed conformal uncertainty & SRI 3-component breakdown.
- `POST /api/recommend-test` — Dynamic Minimum-Test Verification Engine (`TSS` ranking).
- `POST /api/update-prediction` — Closed-loop prediction update conditioned on newly measured laboratory inputs.

---

## Deployment Notes

1. **Backend**: Deploy `uvicorn backend.main:app --host 0.0.0.0 --port 8000` on Render, Railway, or a Linux VM with Python 3.11+.
2. **Frontend**: Build static assets via `cd frontend && npm run build` (outputs `frontend/dist/`) and host on Vercel, Netlify, or Nginx. Set `VITE_API_BASE_URL` to your deployed backend URL if hosting on a separate origin.
