"""
GeoCBR Intelligence - Core ML Engine Loader & Joblib Persistence Layer.
Handles dataset loading, stratified Train/Calibration/Test splitting,
model training, conformal uncertainty calibration, Minimum-Test Verification,
and benchmarking metrics with Joblib persistence.
"""

import hashlib
import os
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional
from sklearn.model_selection import train_test_split

from src.preprocessing import NUMERIC_FEATURES, LAB_TESTS, SoilPreprocessor
from src.models import (
    CBRModelEnsemble,
    get_base_models,
    evaluate_predictions,
    _compute_sample_weights,
    _fit_model,
    CBR_MIN_CLIP,
    CBR_MAX_CLIP,
)
from src.uncertainty import CBRUncertaintyEngine
from src.minimum_test_engine import MinimumTestVerificationEngine


CACHE_DIR = os.path.join("models_cache")
BUNDLE_PATH = os.path.join(CACHE_DIR, "geocbr_bundle.joblib")

SUPPORTED_TEST_KEYS = ["Sieve_Analysis", "Atterberg_Limits", "Proctor_Compaction"]

ADDITIONAL_UNSUPPORTED_TESTS = [
    {
        "test_name": "Hydrometer Analysis (Clay / Silt Fraction)",
        "supported": False,
        "reason": "The 8-feature Soil Feature Vector (SFV) uses total Fines (<75 µm) rather than separate Clay/Silt fractions because the 149-sample experimental benchmark does not report hydrometer splits.",
    },
    {
        "test_name": "Specific Gravity (Gs)",
        "supported": False,
        "reason": "Recorded in the 3,000-row synthetic Indian Master table but absent in the 149-sample experimental benchmark, so it is excluded from the unified ML model inputs.",
    },
    {
        "test_name": "Free Swell Index (FSI / Swell %)",
        "supported": False,
        "reason": "Recorded in the synthetic Indian Master table (with 271 missing values) but absent in the 149-sample experimental benchmark.",
    },
]


def get_illustrative_profiles() -> Dict[str, Dict[str, Any]]:
    """
    Returns 6 illustrative Indian soil profiles for demonstration in the prediction tool.
    Explicitly labeled as illustrative geotechnical profiles (not direct experimental records).
    """
    return {
        "Black Cotton Soil (Illustrative)": {
            "region": "Central India",
            "state": "Madhya Pradesh",
            "soil_type": "Black cotton",
            "soil_classification": "CH (Fat Clay)",
            "compaction_method": "Light",
            "is_experimental": 0.0,
            "is_non_plastic": False,
            "gravel_pct": 2.0,
            "sand_pct": 16.0,
            "fines_pct": 82.0,
            "LL": 62.0,
            "PL": 28.0,
            "PI": 34.0,
            "MDD": 1.58,
            "OMC": 22.5,
            "note": "Illustrative high-plasticity expansive black cotton subgrade profile.",
        },
        "Lateritic Soil (Illustrative)": {
            "region": "Southern India",
            "state": "Karnataka",
            "soil_type": "Lateritic",
            "soil_classification": "SC (Clayey Sand)",
            "compaction_method": "Heavy",
            "is_experimental": 1.0,
            "is_non_plastic": False,
            "gravel_pct": 24.0,
            "sand_pct": 44.0,
            "fines_pct": 32.0,
            "LL": 34.0,
            "PL": 19.0,
            "PI": 15.0,
            "MDD": 2.08,
            "OMC": 12.8,
            "note": "Illustrative tropical lateritic subgrade profile aligned with ASTM D1883-16 domain.",
        },
        "Alluvial Soil (Illustrative)": {
            "region": "Northern India",
            "state": "Uttar Pradesh",
            "soil_type": "Alluvial",
            "soil_classification": "CL (Lean Clay)",
            "compaction_method": "Light",
            "is_experimental": 0.0,
            "is_non_plastic": False,
            "gravel_pct": 1.0,
            "sand_pct": 34.0,
            "fines_pct": 65.0,
            "LL": 36.0,
            "PL": 20.0,
            "PI": 16.0,
            "MDD": 1.82,
            "OMC": 14.5,
            "note": "Illustrative Indo-Gangetic alluvial silty-clayey subgrade profile.",
        },
        "Sandy Soil (Illustrative)": {
            "region": "Western India",
            "state": "Rajasthan",
            "soil_type": "Desert sandy",
            "soil_classification": "SP-SM (Poorly Graded Sand with Silt)",
            "compaction_method": "Heavy",
            "is_experimental": 0.0,
            "is_non_plastic": True,
            "gravel_pct": 3.0,
            "sand_pct": 87.0,
            "fines_pct": 10.0,
            "LL": 0.0,
            "PL": 0.0,
            "PI": 0.0,
            "MDD": 1.88,
            "OMC": 10.2,
            "note": "Illustrative non-plastic arid sandy subgrade profile.",
        },
        "Clayey Soil (Illustrative)": {
            "region": "Eastern India",
            "state": "West Bengal",
            "soil_type": "Clayey",
            "soil_classification": "CL (Lean Clay)",
            "compaction_method": "Light",
            "is_experimental": 0.0,
            "is_non_plastic": False,
            "gravel_pct": 0.0,
            "sand_pct": 22.0,
            "fines_pct": 78.0,
            "LL": 44.0,
            "PL": 21.0,
            "PI": 23.0,
            "MDD": 1.72,
            "OMC": 17.4,
            "note": "Illustrative medium-to-high plasticity clayey subgrade profile.",
        },
        "Gravelly Soil (Illustrative)": {
            "region": "Northeastern India",
            "state": "Assam",
            "soil_type": "Gravelly",
            "soil_classification": "GC (Clayey Gravel)",
            "compaction_method": "Heavy",
            "is_experimental": 0.0,
            "is_non_plastic": False,
            "gravel_pct": 54.0,
            "sand_pct": 28.0,
            "fines_pct": 18.0,
            "LL": 28.0,
            "PL": 17.0,
            "PI": 11.0,
            "MDD": 2.16,
            "OMC": 9.4,
            "note": "Illustrative coarse gravelly subgrade profile with high dry density.",
        },
    }


def _dataset_signature(combined_path: str) -> str:
    stat = os.stat(combined_path)
    raw = f"{combined_path}|{stat.st_size}|{int(stat.st_mtime)}|v2"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def _compute_benchmarks(
    df: pd.DataFrame,
    train_df: pd.DataFrame,
    calib_df: pd.DataFrame,
    test_df: pd.DataFrame,
    ensemble: CBRModelEnsemble,
    uncertainty_engine: CBRUncertaintyEngine,
    test_engine: MinimumTestVerificationEngine,
) -> Dict[str, Any]:
    # 1. 5-fold Stratified Cross-Validation on full combined dataset
    cv_df = ensemble.evaluate_cross_validation(df, n_splits=5)

    # 2. Held-out Experimental vs Combined Independent Test Set
    real_test = test_df[test_df["is_experimental"] == 1]
    real_preds = ensemble.predict_all(real_test)
    comb_preds = ensemble.predict_all(test_df)

    exp_rows = []
    comb_rows = []
    for name in ensemble.fitted_models.keys():
        mr = evaluate_predictions(real_test["CBR"].values, real_preds[name])
        mc = evaluate_predictions(test_df["CBR"].values, comb_preds[name])
        exp_rows.append({"Model": name, **mr})
        comb_rows.append({"Model": name, **mc})

    exp_metrics_df = pd.DataFrame(exp_rows).sort_values("R2", ascending=False)
    comb_metrics_df = pd.DataFrame(comb_rows).sort_values("R2", ascending=False)

    # 3. Conformal uncertainty calibration check on independent test set
    test_eval = uncertainty_engine.verify_calibration_on_test(test_df)

    # 4. Actual vs Predicted on independent test set (primary model)
    primary_name = uncertainty_engine.primary_model_name
    y_true = test_df["CBR"].values
    y_pred = comb_preds[primary_name]
    actual_pred_df = pd.DataFrame({
        "Actual_CBR": y_true,
        "Predicted_CBR": y_pred,
        "Residual": y_true - y_pred,
        "Origin": np.where(test_df["is_experimental"].values == 1, "Experimental (ASTM D1883-16)", "Synthetic (Indian Master)"),
        "Region": test_df["geographical_region"].astype(str).apply(lambda s: s.split("(")[0].strip()).values,
        "Soil_Domain": test_df["soil_domain"].astype(str).values,
    })

    # 5. Feature importance (Random Forest & XGBoost)
    feat_names = NUMERIC_FEATURES + [
        "MDD/OMC Ratio", "Coarse/Fines Ratio", "Gravel/Sand Ratio", "Experimental Flag",
        "Exp×LL", "Exp×PI", "Exp×Fines", "Exp×Gravel", "Exp×MDD", "Exp×OMC"
    ]
    rf_imp = ensemble.fitted_models["Random Forest (RF)"].feature_importances_
    xgb_imp = ensemble.fitted_models["XGBoost (XGB)"].feature_importances_
    fi_df = pd.DataFrame({
        "Feature": feat_names[:len(rf_imp)],
        "RF_Importance_Pct": np.round(rf_imp * 100.0, 2),
        "XGB_Importance_Pct": np.round(xgb_imp * 100.0, 2),
    }).sort_values("RF_Importance_Pct", ascending=False)

    # 6. Region-wise performance on independent test set
    reg_rows = []
    for reg, grp in actual_pred_df.groupby("Region"):
        if len(grp) >= 5:
            m = evaluate_predictions(grp["Actual_CBR"].values, grp["Predicted_CBR"].values)
            reg_rows.append({"Region": reg, "N_Samples": int(len(grp)), **m})
    regional_df = pd.DataFrame(reg_rows).sort_values("RMSE") if reg_rows else pd.DataFrame()

    # 7. Soil-type-wise performance on independent test set
    soil_rows = []
    for dom, grp in actual_pred_df.groupby("Soil_Domain"):
        if len(grp) >= 5:
            m = evaluate_predictions(grp["Actual_CBR"].values, grp["Predicted_CBR"].values)
            soil_rows.append({"Soil_Class": dom, "N_Samples": int(len(grp)), **m})
    soil_perf_df = pd.DataFrame(soil_rows).sort_values("RMSE") if soil_rows else pd.DataFrame()

    # 8. Region-aware Leave-One-Region-Out (LORO) validation (primary model + all models)
    df_reg = df.copy()
    df_reg["macro_region"] = df_reg["geographical_region"].astype(str).apply(lambda s: s.split("(")[0].strip())
    loro_rows = []
    for reg in df_reg["macro_region"].value_counts().index:
        sub_ts = df_reg[df_reg["macro_region"] == reg]
        if len(sub_ts) < 20:
            continue
        sub_tr = df_reg[df_reg["macro_region"] != reg]
        prep = SoilPreprocessor().fit(sub_tr)
        X_tr = prep.transform(sub_tr, scale=True)
        y_tr = sub_tr["CBR"].values
        sw_tr = _compute_sample_weights(sub_tr)
        X_ts = prep.transform(sub_ts, scale=True)
        y_ts = sub_ts["CBR"].values
        base_m = get_base_models()[primary_name]
        m_fitted = _fit_model(base_m, X_tr, y_tr, sw_tr)
        p_ts = np.clip(m_fitted.predict(X_ts), CBR_MIN_CLIP, CBR_MAX_CLIP)
        met = evaluate_predictions(y_ts, p_ts)
        loro_rows.append({
            "Held_Out_Region": reg,
            "N_Samples": int(len(sub_ts)),
            "Model": primary_name,
            **met,
        })
    loro_df = pd.DataFrame(loro_rows).sort_values("RMSE") if loro_rows else pd.DataFrame()

    # 9. Virtual missing-variable table from Minimum-Test Engine
    virtual_exp_df = test_engine.run_virtual_missing_variable_experiment(calib_df, n_samples=len(calib_df))

    return {
        "cv_df": cv_df,
        "exp_metrics_df": exp_metrics_df,
        "comb_metrics_df": comb_metrics_df,
        "test_eval": test_eval,
        "actual_pred_df": actual_pred_df,
        "feature_importance_df": fi_df,
        "regional_df": regional_df,
        "soil_perf_df": soil_perf_df,
        "loro_df": loro_df,
        "virtual_exp_df": virtual_exp_df,
    }


def load_or_train_system() -> Dict[str, Any]:
    """
    Loads the combined dataset and Indian_Soil_CBR_3000_Master.csv,
    and loads or trains the Joblib-persisted ML bundle.
    """
    combined_path = os.path.join("data", "combined_soil_cbr_dataset.csv")
    if not os.path.exists(combined_path):
        from data.merge_datasets import build_combined_dataset
        df = build_combined_dataset()
    else:
        df = pd.read_csv(combined_path)

    master_path = "Indian_Soil_CBR_3000_Master.csv"
    df_master = pd.read_csv(master_path) if os.path.exists(master_path) else pd.DataFrame()

    sig = _dataset_signature(combined_path)
    os.makedirs(CACHE_DIR, exist_ok=True)

    if os.path.exists(BUNDLE_PATH):
        try:
            bundle = joblib.load(BUNDLE_PATH)
            if bundle.get("signature") == sig:
                bundle["df"] = df
                bundle["df_master"] = df_master
                return bundle
        except Exception:
            pass

    # Stratified 70 / 15 / 15 split
    train_df, temp_df = train_test_split(
        df, test_size=0.30, random_state=42, stratify=df["is_experimental"]
    )
    calib_df, test_df = train_test_split(
        temp_df, test_size=0.50, random_state=42, stratify=temp_df["is_experimental"]
    )
    train_df = train_df.reset_index(drop=True)
    calib_df = calib_df.reset_index(drop=True)
    test_df = test_df.reset_index(drop=True)

    ensemble = CBRModelEnsemble().fit(train_df)
    uncertainty_engine = CBRUncertaintyEngine(ensemble).calibrate(calib_df, coverage_level=0.90)
    test_engine = MinimumTestVerificationEngine(uncertainty_engine, alpha=0.40, beta=0.35, gamma=0.25)

    benchmarks = _compute_benchmarks(
        df=df,
        train_df=train_df,
        calib_df=calib_df,
        test_df=test_df,
        ensemble=ensemble,
        uncertainty_engine=uncertainty_engine,
        test_engine=test_engine,
    )

    bundle = {
        "signature": sig,
        "train_df": train_df,
        "calib_df": calib_df,
        "test_df": test_df,
        "ensemble": ensemble,
        "uncertainty_engine": uncertainty_engine,
        "test_engine": test_engine,
        "benchmarks": benchmarks,
    }
    joblib.dump(bundle, BUNDLE_PATH, compress=3)

    bundle["df"] = df
    bundle["df_master"] = df_master
    return bundle


def soil_dict_to_df(soil_input: Dict[str, Any]) -> pd.DataFrame:
    row = {
        "LL": np.nan if soil_input.get("LL") is None else float(soil_input["LL"]),
        "PL": np.nan if soil_input.get("PL") is None else float(soil_input["PL"]),
        "PI": np.nan if soil_input.get("PI") is None else float(soil_input["PI"]),
        "fines_pct": np.nan if soil_input.get("fines_pct") is None else float(soil_input["fines_pct"]),
        "sand_pct": np.nan if soil_input.get("sand_pct") is None else float(soil_input["sand_pct"]),
        "gravel_pct": np.nan if soil_input.get("gravel_pct") is None else float(soil_input["gravel_pct"]),
        "MDD": np.nan if soil_input.get("MDD") is None else float(soil_input["MDD"]),
        "OMC": np.nan if soil_input.get("OMC") is None else float(soil_input["OMC"]),
        "is_experimental": float(soil_input.get("is_experimental", 1.0)),
    }
    return pd.DataFrame([row])


def run_prediction(bundle: Dict[str, Any], soil_input: Dict[str, Any]) -> Dict[str, Any]:
    uncertainty_engine: CBRUncertaintyEngine = bundle["uncertainty_engine"]
    sample_df = soil_dict_to_df(soil_input)
    res = uncertainty_engine.predict_with_uncertainty(sample_df)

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
            "Model": name,
            "Predicted CBR (%)": round(float(arr[0]), 2),
            "Role": "Primary Predictor" if name == uncertainty_engine.primary_model_name else "Ensemble Member",
        }
        for name, arr in res["all_model_predictions"].items()
    ]

    missing_features = [f for f in NUMERIC_FEATURES if pd.isna(sample_df.iloc[0][f])]

    return {
        "predicted_cbr": pred_cbr,
        "ensemble_mean_cbr": round(float(res["ensemble_mean_cbr"][0]), 2),
        "primary_model": uncertainty_engine.primary_model_name,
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


def run_test_recommendation(
    bundle: Dict[str, Any],
    soil_input: Dict[str, Any],
    alpha: float = 0.40,
    beta: float = 0.35,
    gamma: float = 0.25,
) -> Dict[str, Any]:
    test_engine: MinimumTestVerificationEngine = bundle["test_engine"]
    total_w = max(1e-4, alpha + beta + gamma)
    test_engine.alpha = alpha / total_w
    test_engine.beta = beta / total_w
    test_engine.gamma = gamma / total_w

    sample_series = soil_dict_to_df(soil_input).iloc[0]
    rec = test_engine.recommend_next_test(sample_series)
    rec["unsupported_tests"] = ADDITIONAL_UNSUPPORTED_TESTS
    return rec
