"""
FastAPI Application for Intelligent CBR Prediction and Geotechnical Reliability Assessment.
"""

import os
from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.schemas import SoilInputRequest, RecommendTestRequest, UpdatePredictionRequest
from backend.ml_service import ml_service, PROJECT_ROOT


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not ml_service.is_ready:
        ml_service.initialize()
    yield


app = FastAPI(
    title="Intelligent CBR Prediction & Geotechnical Reliability API",
    description="Closed-Loop Machine Learning Framework with Conformal Uncertainty and Minimum-Test Verification",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok" if ml_service.is_ready else "initializing",
        "models_loaded": list(ml_service.ensemble.fitted_models.keys()) if ml_service.is_ready else [],
        "primary_model": ml_service.uncertainty_engine.primary_model_name if ml_service.is_ready else None,
        "dataset_rows": len(ml_service.df) if ml_service.is_ready else 0,
    }


@app.get("/api/dataset-summary")
def get_dataset_summary():
    if not ml_service.is_ready:
        raise HTTPException(status_code=503, detail="ML service is still initializing.")
    return ml_service.cached_dataset_summary


@app.get("/api/dataset-records")
def get_dataset_records(
    search: Optional[str] = Query(default=None),
    origin: Optional[str] = Query(default=None, description="all | experimental | synthetic"),
    sort_by: str = Query(default="CBR"),
    sort_dir: str = Query(default="desc"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=15, ge=1, le=100),
):
    if not ml_service.is_ready:
        raise HTTPException(status_code=503, detail="ML service is still initializing.")

    df = ml_service.df.copy()
    if origin == "experimental":
        df = df[df["is_experimental"] == 1]
    elif origin == "synthetic":
        df = df[df["is_experimental"] == 0]

    if search:
        q = search.strip().lower()
        mask = (
            df["S_No"].astype(str).str.lower().str.contains(q, na=False)
            | df["soil_domain"].astype(str).str.lower().str.contains(q, na=False)
            | df["geographical_region"].astype(str).str.lower().str.contains(q, na=False)
            | df["source_study"].astype(str).str.lower().str.contains(q, na=False)
        )
        df = df[mask]

    if sort_by in df.columns:
        df = df.sort_values(by=sort_by, ascending=(sort_dir.lower() == "asc"))

    total = len(df)
    start = (page - 1) * page_size
    end = start + page_size
    page_df = df.iloc[start:end].fillna("")

    return {
        "total": int(total),
        "page": page,
        "page_size": page_size,
        "records": page_df.to_dict(orient="records"),
    }


@app.get("/api/dataset-download")
def download_dataset():
    path = os.path.join(PROJECT_ROOT, "data", "combined_soil_cbr_dataset.csv")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Combined dataset file not found.")
    return FileResponse(path, media_type="text/csv", filename="combined_soil_cbr_dataset.csv")


@app.get("/api/model-performance")
def get_model_performance():
    if not ml_service.is_ready:
        raise HTTPException(status_code=503, detail="ML service is still initializing.")
    return ml_service.cached_performance


@app.post("/api/predict")
def predict_cbr(req: SoilInputRequest):
    if not ml_service.is_ready:
        raise HTTPException(status_code=503, detail="ML service is still initializing.")
    return ml_service.predict(req)


@app.post("/api/reliability")
def assess_reliability(req: SoilInputRequest):
    if not ml_service.is_ready:
        raise HTTPException(status_code=503, detail="ML service is still initializing.")
    pred = ml_service.predict(req)
    return {
        "predicted_cbr": pred["predicted_cbr"],
        "lower_bound_90": pred["lower_bound_90"],
        "upper_bound_90": pred["upper_bound_90"],
        "interval_width": pred["interval_width"],
        "nominal_coverage_pct": pred["nominal_coverage_pct"],
        "sri": pred["sri"],
        "reliability_classification": pred["reliability_classification"],
        "model_disagreement_std": pred["model_disagreement_std"],
        "domain_distance": pred["domain_distance"],
        "domain_assessment": pred["domain_assessment"],
        "sri_breakdown": pred["sri_breakdown"],
    }


@app.post("/api/recommend-test")
def recommend_test(req: RecommendTestRequest):
    if not ml_service.is_ready:
        raise HTTPException(status_code=503, detail="ML service is still initializing.")
    return ml_service.recommend_test(req.soil, alpha=req.alpha, beta=req.beta, gamma=req.gamma)


@app.post("/api/update-prediction")
def update_prediction(req: UpdatePredictionRequest):
    if not ml_service.is_ready:
        raise HTTPException(status_code=503, detail="ML service is still initializing.")
    return ml_service.update_prediction(req.initial_soil, req.new_measurements)
