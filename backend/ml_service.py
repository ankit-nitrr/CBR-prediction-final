"""
ML Service Layer for FastAPI Backend.
Reuses the existing src/ preprocessing, models, uncertainty, minimum-test,
and closed-loop modules directly without fabricated or hardcoded predictions.
"""

import os
import sys
import numpy as np
import pandas as pd
from typing import Dict, Any, List
from sklearn.model_selection import train_test_split

# Ensure project root is importable
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.preprocessing import NUMERIC_FEATURES, LAB_TESTS
from src.models import CBRModelEnsemble, evaluate_predictions
from src.uncertainty import CBRUncertaintyEngine
from src.minimum_test_engine import MinimumTestVerificationEngine
from backend.schemas import SoilInputRequest


FEATURE_DESCRIPTIONS = [
    {"name": "LL", "label": "Liquid Limit (%)", "unit": "%", "test": "Atterberg Limits", "range": "0.0 - 95.0"},
    {"name": "PL", "label": "Plastic Limit (%)", "unit": "%", "test": "Atterberg Limits", "range": "0.0 - 50.0"},
    {"name": "PI", "label": "Plasticity Index (%)", "unit": "%", "test": "Atterberg Limits (LL - PL)", "range": "0.0 - 55.0"},
    {"name": "fines_pct", "label": "Fines Content (< 75 µm)", "unit": "%", "test": "Sieve Analysis", "range": "0.0 - 98.0"},
    {"name": "sand_pct", "label": "Sand Content (0.075 - 4.75 mm)", "unit": "%", "test": "Sieve Analysis", "range": "0.0 - 96.0"},
    {"name": "gravel_pct", "label": "Gravel Content (> 4.75 mm)", "unit": "%", "test": "Sieve Analysis", "range": "0.0 - 80.0"},
    {"name": "MDD", "label": "Maximum Dry Density (MDD)", "unit": "g/cm³", "test": "Proctor Compaction", "range": "1.35 - 2.35"},
    {"name": "OMC", "label": "Optimum Moisture Content (OMC)", "unit": "%", "test": "Proctor Compaction", "range": "5.0 - 35.0"},
]

UNSUPPORTED_TESTS_NOTE = [
    {
        "test_name": "Specific Gravity (Gs)",
        "supported": False,
        "reason": "Not included in the 8-feature Soil Feature Vector (SFV) used by the trained models (present only in the synthetic 3,000-row table, absent in the 149-sample experimental benchmark)."
    },
    {
        "test_name": "Swelling Characteristics (FSI / Swell %)",
        "supported": False,
        "reason": "Not included in the 8-feature Soil Feature Vector (SFV) used by the trained models (absent in the 149-sample experimental benchmark)."
    },
]


class GeotechnicalMLService:
    def __init__(self):
        self.df: pd.DataFrame = pd.DataFrame()
        self.train_df: pd.DataFrame = pd.DataFrame()
        self.calib_df: pd.DataFrame = pd.DataFrame()
        self.test_df: pd.DataFrame = pd.DataFrame()
        self.ensemble: CBRModelEnsemble = CBRModelEnsemble()
        self.uncertainty_engine: CBRUncertaintyEngine | None = None
        self.test_engine: MinimumTestVerificationEngine | None = None
        self.cached_performance: Dict[str, Any] = {}
        self.cached_dataset_summary: Dict[str, Any] = {}
        self.is_ready: bool = False

    def initialize(self):
        combined_path = os.path.join(PROJECT_ROOT, "data", "combined_soil_cbr_dataset.csv")
        if not os.path.exists(combined_path):
            from data.merge_datasets import build_combined_dataset
            self.df = build_combined_dataset(
                existing_path=os.path.join(PROJECT_ROOT, "data", "soil_cbr_dataset.csv"),
                uploaded_path=os.path.join(PROJECT_ROOT, "Indian_Soil_CBR_3000_Master.csv"),
                output_path=combined_path,
            )
        else:
            self.df = pd.read_csv(combined_path)

        # Stratified 70 / 15 / 15 split matching run_experiments.py
        train_df, temp_df = train_test_split(
            self.df, test_size=0.30, random_state=42, stratify=self.df["is_experimental"]
        )
        calib_df, test_df = train_test_split(
            temp_df, test_size=0.50, random_state=42, stratify=temp_df["is_experimental"]
        )
        self.train_df = train_df.reset_index(drop=True)
        self.calib_df = calib_df.reset_index(drop=True)
        self.test_df = test_df.reset_index(drop=True)

        self.ensemble = CBRModelEnsemble().fit(self.train_df)
        self.uncertainty_engine = CBRUncertaintyEngine(self.ensemble).calibrate(
            self.calib_df, coverage_level=0.90
        )
        self.test_engine = MinimumTestVerificationEngine(
            self.uncertainty_engine, alpha=0.40, beta=0.35, gamma=0.25
        )
        self.test_engine.run_virtual_missing_variable_experiment(
            self.calib_df, n_samples=len(self.calib_df)
        )

        self._compute_dataset_summary()
        self._compute_model_performance()
        self.is_ready = True

    def _compute_dataset_summary(self):
        df = self.df
        n_exp = int((df["is_experimental"] == 1).sum())
        n_syn = int((df["is_experimental"] == 0).sum())

        # Extract macro regions cleanly
        macro_regions = (
            df["geographical_region"]
            .astype(str)
            .apply(lambda s: s.split("(")[0].strip())
            .value_counts()
        )
        region_dist = [
            {"region": k, "count": int(v)} for k, v in macro_regions.items()
        ]
        soil_dist = [
            {"soil_domain": k, "count": int(v)}
            for k, v in df["soil_domain"].value_counts().head(12).items()
        ]

        self.cached_dataset_summary = {
            "total_observations": int(len(df)),
            "experimental_observations": n_exp,
            "synthetic_observations": n_syn,
            "regions_represented": int(len(macro_regions)),
            "soil_classes_count": int(df["soil_domain"].nunique()),
            "ml_algorithms_count": len(self.ensemble.fitted_models),
            "nominal_confidence_level_pct": 90,
            "cbr_stats": {
                "min": round(float(df["CBR"].min()), 2),
                "max": round(float(df["CBR"].max()), 2),
                "mean": round(float(df["CBR"].mean()), 2),
                "std": round(float(df["CBR"].std()), 2),
            },
            "regional_distribution": region_dist,
            "soil_type_distribution": soil_dist,
            "feature_descriptions": FEATURE_DESCRIPTIONS,
            "limitations": [
                "3,000 records from Indian_Soil_CBR_3000_Master.csv are synthetically generated (Hierarchical Dirichlet + stochastic CBR) and explicitly flagged with is_experimental = 0.",
                "149 records from Nagaraju et al. (Buildings 2023) are genuine ASTM D1883-16 laboratory soaked CBR specimens from lateritic subgrades (is_experimental = 1).",
                "Models should be treated as geotechnical decision-support tools and do not replace mandatory site-specific laboratory verification for critical highway infrastructure.",
            ],
        }

    def _compute_model_performance(self):
        # 5-fold CV on full combined dataset
        cv_df = self.ensemble.evaluate_cross_validation(self.df, n_splits=5)
        cv_records = [
            {
                "model": row["Model"],
                "r2_mean": round(float(row["R2_Mean"]), 4),
                "r2_std": round(float(row["R2_Std"]), 4),
                "rmse_mean": round(float(row["RMSE_Mean"]), 3),
                "rmse_std": round(float(row["RMSE_Std"]), 3),
                "mae_mean": round(float(row["MAE_Mean"]), 3),
                "mae_std": round(float(row["MAE_Std"]), 3),
            }
            for _, row in cv_df.iterrows()
        ]

        # Held-out experimental vs combined test set metrics
        real_test = self.test_df[self.test_df["is_experimental"] == 1]
        real_preds = self.ensemble.predict_all(real_test)
        comb_preds = self.ensemble.predict_all(self.test_df)

        experimental_metrics = []
        combined_metrics = []
        for name in self.ensemble.fitted_models.keys():
            mr = evaluate_predictions(real_test["CBR"].values, real_preds[name])
            mc = evaluate_predictions(self.test_df["CBR"].values, comb_preds[name])
            experimental_metrics.append({"model": name, **mr})
            combined_metrics.append({"model": name, **mc})

        # Uncertainty calibration verification on test set
        test_eval = self.uncertainty_engine.verify_calibration_on_test(self.test_df)

        # Actual vs predicted & residuals for primary model
        primary_name = self.uncertainty_engine.primary_model_name
        y_true = self.test_df["CBR"].values
        y_pred = comb_preds[primary_name]
        is_exp = self.test_df["is_experimental"].values
        actual_vs_predicted = [
            {
                "actual": round(float(yt), 2),
                "predicted": round(float(yp), 2),
                "residual": round(float(yt - yp), 2),
                "origin": "Experimental" if int(ie) == 1 else "Synthetic",
            }
            for yt, yp, ie in zip(y_true, y_pred, is_exp)
        ]

        # Residual histogram
        residuals = y_true - y_pred
        counts, bin_edges = np.histogram(residuals, bins=16)
        residual_bins = [
            {
                "bin": f"{bin_edges[i]:.1f} to {bin_edges[i+1]:.1f}",
                "count": int(counts[i]),
            }
            for i in range(len(counts))
        ]

        # Feature importance from Random Forest (first 8 lab features + derived)
        rf_model = self.ensemble.fitted_models["Random Forest (RF)"]
        feat_names = NUMERIC_FEATURES + [
            "MDD/OMC Ratio", "Coarse/Fines Ratio", "Gravel/Sand Ratio", "Experimental Flag",
            "Exp×LL", "Exp×PI", "Exp×Fines", "Exp×Gravel", "Exp×MDD", "Exp×OMC"
        ]
        importances = rf_model.feature_importances_
        feature_importance = sorted(
            [
                {"feature": fn, "importance": round(float(imp) * 100.0, 2)}
                for fn, imp in zip(feat_names[:len(importances)], importances)
            ],
            key=lambda x: x["importance"],
            reverse=True,
        )[:10]

        # Regional performance on held-out test set
        test_with_pred = self.test_df.copy()
        test_with_pred["pred"] = y_pred
        test_with_pred["macro_region"] = (
            test_with_pred["geographical_region"].astype(str).apply(lambda s: s.split("(")[0].strip())
        )
        regional_perf = []
        for reg, grp in test_with_pred.groupby("macro_region"):
            if len(grp) >= 5:
                m = evaluate_predictions(grp["CBR"].values, grp["pred"].values)
                regional_perf.append({
                    "region": reg,
                    "n_samples": int(len(grp)),
                    "r2": m["R2"],
                    "rmse": m["RMSE"],
                    "mae": m["MAE"],
                })

        self.cached_performance = {
            "primary_model": primary_name,
            "cross_validation_5fold": cv_records,
            "experimental_test_metrics": sorted(experimental_metrics, key=lambda x: x["R2"], reverse=True),
            "combined_test_metrics": sorted(combined_metrics, key=lambda x: x["R2"], reverse=True),
            "uncertainty_calibration": {
                "nominal_coverage_pct": 90.0,
                "empirical_coverage_pct": test_eval["empirical_coverage_pct"],
                "mean_prediction_interval_width": round(float(test_eval["mean_prediction_interval_width"]), 2),
                "conformal_quantile_overall": round(float(self.uncertainty_engine.calibrated_residual_quantile), 2),
                "conformal_quantile_experimental": round(float(self.uncertainty_engine.domain_quantiles.get(1.0, self.uncertainty_engine.calibrated_residual_quantile)), 2),
                "conformal_quantile_synthetic": round(float(self.uncertainty_engine.domain_quantiles.get(0.0, self.uncertainty_engine.calibrated_residual_quantile)), 2),
            },
            "actual_vs_predicted": actual_vs_predicted,
            "residual_distribution": residual_bins,
            "feature_importance": feature_importance,
            "regional_performance": sorted(regional_perf, key=lambda x: x["rmse"]),
        }

    @staticmethod
    def _soil_request_to_df(req: SoilInputRequest) -> pd.DataFrame:
        row = {
            "LL": np.nan if req.LL is None else float(req.LL),
            "PL": np.nan if req.PL is None else float(req.PL),
            "PI": np.nan if req.PI is None else float(req.PI),
            "fines_pct": np.nan if req.fines_pct is None else float(req.fines_pct),
            "sand_pct": np.nan if req.sand_pct is None else float(req.sand_pct),
            "gravel_pct": np.nan if req.gravel_pct is None else float(req.gravel_pct),
            "MDD": np.nan if req.MDD is None else float(req.MDD),
            "OMC": np.nan if req.OMC is None else float(req.OMC),
            "is_experimental": float(req.is_experimental),
        }
        return pd.DataFrame([row])

    def predict(self, req: SoilInputRequest) -> Dict[str, Any]:
        sample_df = self._soil_request_to_df(req)
        res = self.uncertainty_engine.predict_with_uncertainty(sample_df)

        pred_cbr = round(float(res["predicted_cbr"][0]), 2)
        lower_cbr = round(float(res["cbr_lower_90"][0]), 2)
        upper_cbr = round(float(res["cbr_upper_90"][0]), 2)
        piw = round(float(res["interval_width"][0]), 2)
        ensemble_std = round(float(res["ensemble_std"][0]), 2)
        domain_dist = round(float(res["domain_distance"][0]), 2)
        sri = round(float(res["sri"][0]), 1)
        status_str = res["status"][0]

        # Exact SRI component scores from src/uncertainty.py
        agreement_score = round(float(np.clip(100.0 - (ensemble_std * 12.0), 10.0, 100.0)), 1)
        interval_sharpness_score = round(float(np.clip(100.0 - (piw * 2.5), 10.0, 100.0)), 1)
        domain_proximity_score = round(float(np.clip(100.0 - (domain_dist * 10.0), 10.0, 100.0)), 1)

        if domain_dist <= 3.0:
            domain_assessment = "In-Domain (Well represented in training distribution)"
        elif domain_dist <= 5.5:
            domain_assessment = "Near-Boundary (Moderate extrapolation; interpret with caution)"
        else:
            domain_assessment = "Out-of-Distribution (Outside training domain; laboratory testing recommended)"

        individual_models = [
            {
                "model": name,
                "predicted_cbr": round(float(arr[0]), 2),
                "is_primary": name == self.uncertainty_engine.primary_model_name,
            }
            for name, arr in res["all_model_predictions"].items()
        ]

        missing_features = [f for f in NUMERIC_FEATURES if pd.isna(sample_df.iloc[0][f])]

        return {
            "predicted_cbr": pred_cbr,
            "primary_model": self.uncertainty_engine.primary_model_name,
            "lower_bound_90": lower_cbr,
            "upper_bound_90": upper_cbr,
            "interval_width": piw,
            "nominal_coverage_pct": 90,
            "sri": sri,
            "reliability_classification": status_str,
            "model_disagreement_std": ensemble_std,
            "domain_distance": domain_dist,
            "domain_assessment": domain_assessment,
            "sri_breakdown": {
                "agreement_score": agreement_score,
                "agreement_weight": 0.35,
                "interval_sharpness_score": interval_sharpness_score,
                "interval_weight": 0.40,
                "domain_proximity_score": domain_proximity_score,
                "domain_weight": 0.25,
            },
            "individual_models": individual_models,
            "missing_features": missing_features,
        }

    def recommend_test(self, req: SoilInputRequest, alpha: float = 0.40, beta: float = 0.35, gamma: float = 0.25) -> Dict[str, Any]:
        total_w = max(1e-4, alpha + beta + gamma)
        self.test_engine.alpha = alpha / total_w
        self.test_engine.beta = beta / total_w
        self.test_engine.gamma = gamma / total_w

        sample_series = self._soil_request_to_df(req).iloc[0]
        rec = self.test_engine.recommend_next_test(sample_series)
        rec["unsupported_tests"] = UNSUPPORTED_TESTS_NOTE
        return rec

    def update_prediction(self, initial_req: SoilInputRequest, new_measurements: Dict[str, Any]) -> Dict[str, Any]:
        before = self.predict(initial_req)

        updated_data = initial_req.model_dump()
        for k, v in new_measurements.items():
            if k in updated_data and v is not None:
                updated_data[k] = v

        # Auto-recompute PI if LL and PL are now both present and not NP
        if not updated_data.get("is_non_plastic", False):
            if updated_data.get("LL") is not None and updated_data.get("PL") is not None:
                updated_data["PI"] = round(float(updated_data["LL"]) - float(updated_data["PL"]), 3)

        updated_req = SoilInputRequest(**updated_data)
        after = self.predict(updated_req)

        return {
            "before": before,
            "after": after,
            "comparison": {
                "delta_cbr": round(after["predicted_cbr"] - before["predicted_cbr"], 2),
                "delta_interval_width": round(after["interval_width"] - before["interval_width"], 2),
                "delta_sri": round(after["sri"] - before["sri"], 1),
                "delta_disagreement": round(after["model_disagreement_std"] - before["model_disagreement_std"], 2),
                "uncertainty_reduction_pct": round(
                    ((before["interval_width"] - after["interval_width"]) / max(1e-4, before["interval_width"])) * 100.0,
                    1,
                ),
            },
            "note": "This update conditions the trained ensemble on newly measured laboratory inputs. It does not retrain or recalibrate model weights.",
        }


ml_service = GeotechnicalMLService()
