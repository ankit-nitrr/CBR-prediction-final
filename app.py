"""
GeoCBR Intelligence
Intelligent CBR Prediction and Geotechnical Reliability Assessment of Indian Soils
A Closed-Loop Machine Learning Framework with Conformal Uncertainty and Minimum-Test Verification.

Developer: Aditya Kumar Soni (Roll No: 23114007)
Department of Civil Engineering, National Institute of Technology Raipur
B.Tech Final Year Project
"""

import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

pio.templates.default = "plotly_white"

from src.engine_loader import (
    load_or_train_system,
    run_prediction,
    run_test_recommendation,
    get_illustrative_profiles,
    ADDITIONAL_UNSUPPORTED_TESTS,
)
from src.report_generator import generate_prediction_pdf
from src.ui_styles import (
    get_custom_css,
    get_navbar_html,
    get_hero_pavement_svg,
    get_cbr_apparatus_svg,
)

# -----------------------------------------------------------------------------
# Page Config & CSS
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="GeoCBR Intelligence | CBR Prediction & Reliability",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(get_custom_css(), unsafe_allow_html=True)
st.markdown(get_navbar_html(), unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Load Cached / Joblib-Persisted ML System
# -----------------------------------------------------------------------------
@st.cache_resource(show_spinner="Loading GeoCBR Intelligence ML & Conformal Engine...")
def get_system():
    return load_or_train_system()


bundle = get_system()
df_combined: pd.DataFrame = bundle["df"]
df_master: pd.DataFrame = bundle["df_master"]
benchmarks = bundle["benchmarks"]
uncertainty_engine = bundle["uncertainty_engine"]
ensemble = bundle["ensemble"]

# Dynamic dataset statistics
total_obs = int(len(df_combined))
n_exp = int((df_combined["is_experimental"] == 1).sum())
n_syn = int((df_combined["is_experimental"] == 0).sum())
macro_regions = (
    df_combined["geographical_region"]
    .astype(str)
    .apply(lambda s: s.split("(")[0].strip())
    .nunique()
)
n_models = len(ensemble.fitted_models)
nominal_cov = 90

# Input options
REGION_OPTIONS = (
    sorted(df_master["Region"].dropna().unique().tolist())
    if not df_master.empty
    else ["Central India", "Eastern India", "Northern India", "Northeastern India", "Southern India", "Western India"]
)
STATE_OPTIONS = (
    sorted(df_master["Representative_State"].dropna().unique().tolist())
    if not df_master.empty
    else ["Chhattisgarh", "Madhya Pradesh", "Maharashtra", "Karnataka", "Uttar Pradesh"]
)
SOIL_TYPE_OPTIONS = (
    sorted(df_master["Geological_Soil_Type"].dropna().unique().tolist())
    if not df_master.empty
    else ["Lateritic", "Black cotton", "Alluvial", "Red", "Clayey", "Sandy", "Gravelly"]
)
USCS_OPTIONS = sorted(df_combined["soil_domain"].dropna().unique().tolist())


# -----------------------------------------------------------------------------
# Session State
# -----------------------------------------------------------------------------
DEFAULT_SOIL = {
    "region": "Central India",
    "state": "Chhattisgarh",
    "soil_type": "Lateritic",
    "soil_classification": "SC (Clayey Sand)" if "SC (Clayey Sand)" in USCS_OPTIONS else USCS_OPTIONS[0],
    "compaction_method": "Heavy",
    "is_experimental": 1.0,
    "sieve_unavail": False,
    "atterberg_unavail": False,
    "proctor_unavail": False,
    "is_non_plastic": False,
    "gravel_pct": 24.0,
    "sand_pct": 44.0,
    "fines_pct": 32.0,
    "LL": 34.0,
    "PL": 19.0,
    "MDD": 2.08,
    "OMC": 12.8,
}

for k, v in DEFAULT_SOIL.items():
    if f"inp_{k}" not in st.session_state:
        st.session_state[f"inp_{k}"] = v

if "latest_soil_input" not in st.session_state:
    st.session_state["latest_soil_input"] = None
if "latest_prediction" not in st.session_state:
    st.session_state["latest_prediction"] = None
if "closed_loop_history" not in st.session_state:
    st.session_state["closed_loop_history"] = []
if "closed_loop_soil" not in st.session_state:
    st.session_state["closed_loop_soil"] = None


def build_soil_payload_from_state() -> dict:
    sieve_unavail = st.session_state["inp_sieve_unavail"]
    att_unavail = st.session_state["inp_atterberg_unavail"]
    proc_unavail = st.session_state["inp_proctor_unavail"]
    is_np = st.session_state["inp_is_non_plastic"]

    if att_unavail:
        ll, pl, pi = None, None, None
    elif is_np:
        ll, pl, pi = 0.0, 0.0, 0.0
    else:
        ll = float(st.session_state["inp_LL"])
        pl = float(st.session_state["inp_PL"])
        pi = round(max(0.0, ll - pl), 3)

    return {
        "region": st.session_state["inp_region"],
        "state": st.session_state["inp_state"],
        "soil_type": st.session_state["inp_soil_type"],
        "soil_classification": st.session_state["inp_soil_classification"],
        "compaction_method": st.session_state["inp_compaction_method"],
        "is_experimental": float(st.session_state["inp_is_experimental"]),
        "is_non_plastic": bool(is_np),
        "gravel_pct": None if sieve_unavail else float(st.session_state["inp_gravel_pct"]),
        "sand_pct": None if sieve_unavail else float(st.session_state["inp_sand_pct"]),
        "fines_pct": None if sieve_unavail else float(st.session_state["inp_fines_pct"]),
        "LL": ll,
        "PL": pl,
        "PI": pi,
        "MDD": None if proc_unavail else float(st.session_state["inp_MDD"]),
        "OMC": None if proc_unavail else float(st.session_state["inp_OMC"]),
    }


def apply_profile_to_state(prof: dict):
    st.session_state["inp_region"] = prof["region"] if prof["region"] in REGION_OPTIONS else REGION_OPTIONS[0]
    st.session_state["inp_state"] = prof["state"] if prof["state"] in STATE_OPTIONS else STATE_OPTIONS[0]
    st.session_state["inp_soil_type"] = prof["soil_type"] if prof["soil_type"] in SOIL_TYPE_OPTIONS else SOIL_TYPE_OPTIONS[0]
    st.session_state["inp_soil_classification"] = (
        prof["soil_classification"] if prof["soil_classification"] in USCS_OPTIONS else USCS_OPTIONS[0]
    )
    st.session_state["inp_compaction_method"] = prof["compaction_method"]
    st.session_state["inp_is_experimental"] = float(prof["is_experimental"])
    st.session_state["inp_sieve_unavail"] = False
    st.session_state["inp_atterberg_unavail"] = False
    st.session_state["inp_proctor_unavail"] = False
    st.session_state["inp_is_non_plastic"] = bool(prof["is_non_plastic"])
    st.session_state["inp_gravel_pct"] = float(prof["gravel_pct"])
    st.session_state["inp_sand_pct"] = float(prof["sand_pct"])
    st.session_state["inp_fines_pct"] = float(prof["fines_pct"])
    st.session_state["inp_LL"] = float(prof["LL"])
    st.session_state["inp_PL"] = float(prof["PL"])
    st.session_state["inp_MDD"] = float(prof["MDD"])
    st.session_state["inp_OMC"] = float(prof["OMC"])


def reset_inputs_to_default():
    for k, v in DEFAULT_SOIL.items():
        st.session_state[f"inp_{k}"] = v


def sri_pill_html(sri: float, status: str) -> str:
    if sri >= 75.0:
        return f'<span class="pill-high">{status}</span>'
    if sri >= 55.0:
        return f'<span class="pill-mod">{status}</span>'
    return f'<span class="pill-low">{status}</span>'


def irc_subgrade_interpretation(cbr: float) -> str:
    if cbr < 3.0:
        return "Very Poor Subgrade (CBR < 3%): Typically requires subgrade replacement, stabilization, or capping per IRC:37."
    if cbr < 5.0:
        return "Poor to Fair Subgrade (CBR 3–5%): Requires substantial granular subbase/base thickness; verify soaked strength in lab."
    if cbr < 10.0:
        return "Fair to Good Subgrade (CBR 5–10%): Suitable for conventional flexible pavement design under IRC:37."
    if cbr < 20.0:
        return "Good Subgrade (CBR 10–20%): Strong subgrade support enabling economical pavement layer thicknesses."
    return "Very Good / Granular Subgrade (CBR ≥ 20%): High bearing capacity typical of compacted lateritic or gravelly subgrades."


# =============================================================================
# 1. HERO SECTION
# =============================================================================
st.markdown('<div id="home"></div>', unsafe_allow_html=True)
hero_col1, hero_col2 = st.columns([1.15, 1.0], gap="large")

with hero_col1:
    st.markdown(
        """
        <div class="geo-hero">
            <div class="geo-badge">NIT Raipur · Geotechnical ML Research</div>
            <h1 class="geo-hero-title">Predict Soil Strength. Reduce Testing. Improve Engineering Decisions.</h1>
            <p class="geo-hero-subtitle">
                <strong>Intelligent CBR Prediction and Geotechnical Reliability Assessment of Indian Soils</strong> —
                a closed-loop machine learning framework with conformal uncertainty intervals and minimum-test verification.
            </p>
            <div class="geo-btn-row">
                <a href="#prediction-tool" class="geo-btn-primary">Start CBR Prediction</a>
                <a href="#methodology" class="geo-btn-secondary">Explore Methodology</a>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with hero_col2:
    st.markdown(get_hero_pavement_svg(), unsafe_allow_html=True)

st.write("")
s1, s2, s3, s4 = st.columns(4, gap="medium")
with s1:
    st.markdown(
        f'<div class="geo-stat-card"><div class="geo-stat-label">Total Observations</div>'
        f'<div class="geo-stat-value">{total_obs:,}</div>'
        f'<div class="geo-stat-sub">{n_exp} Experimental + {n_syn:,} Synthetic</div></div>',
        unsafe_allow_html=True,
    )
with s2:
    st.markdown(
        f'<div class="geo-stat-card"><div class="geo-stat-label">Geographical Regions</div>'
        f'<div class="geo-stat-value">{macro_regions}</div>'
        f'<div class="geo-stat-sub">6 Indian Zones + Laterite Benchmark</div></div>',
        unsafe_allow_html=True,
    )
with s3:
    st.markdown(
        f'<div class="geo-stat-card"><div class="geo-stat-label">ML Algorithms</div>'
        f'<div class="geo-stat-value">{n_models}</div>'
        f'<div class="geo-stat-sub">MLR · RF · SVR · XGBoost · ANN</div></div>',
        unsafe_allow_html=True,
    )
with s4:
    st.markdown(
        f'<div class="geo-stat-card"><div class="geo-stat-label">Nominal Coverage</div>'
        f'<div class="geo-stat-value">{nominal_cov}%</div>'
        f'<div class="geo-stat-sub">Split Conformal Calibration</div></div>',
        unsafe_allow_html=True,
    )


# =============================================================================
# 2. UNDERSTANDING CBR & RESEARCH MOTIVATION
# =============================================================================
st.markdown('<div id="about-cbr" class="geo-section-anchor"></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="geo-section-kicker">Geotechnical Background</div>
    <h2 class="geo-section-title">Understanding California Bearing Ratio (CBR)</h2>
    <p class="geo-section-desc">
        CBR evaluates the mechanical bearing strength of highway subgrades relative to standard crushed limestone,
        directly governing flexible pavement layer thicknesses under IRC:37 and AASHTO design.
    </p>
    """,
    unsafe_allow_html=True,
)

cbr_c1, cbr_c2 = st.columns([1.15, 1.0], gap="large")
with cbr_c1:
    st.markdown(
        """
        <div class="geo-card">
            <h4>Key Engineering Concepts</h4>
            <ul>
                <li><strong>Soaked vs. Unsoaked CBR:</strong> Unsoaked CBR tests strength at OMC; Soaked CBR immerses the specimen for <strong>96 hours (4 days)</strong> to simulate monsoon saturation.</li>
                <li><strong>Laboratory Procedure (IS 2720-16 / ASTM D1883):</strong> A 50 mm plunger penetrates a compacted 150 mm specimen at 1.25 mm/min; loads at 2.5 mm and 5.0 mm are compared to standard loads.</li>
                <li><strong>Role of Machine Learning:</strong> ML assists rapid preliminary CBR estimation and test prioritization, but does <em>not</em> replace mandatory laboratory verification for final design.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(r"\text{CBR (\%)} = \left( \frac{\text{Measured Test Load}}{\text{Standard Load}} \right) \times 100")

with cbr_c2:
    st.markdown(get_cbr_apparatus_svg(), unsafe_allow_html=True)

with st.expander("Conventional Laboratory Testing vs. ML-Assisted CBR Prediction & Research Motivation"):
    comp_df = pd.DataFrame(
        [
            {"Aspect": "Turnaround Time", "Conventional Lab CBR": "5–7 days (incl. 96-hr soaking)", "GeoCBR ML Framework": "Instant preliminary screening"},
            {"Aspect": "Partial Soil Data", "Conventional Lab CBR": "Requires full compacted specimen", "GeoCBR ML Framework": "Imputes missing tests & ranks next best test"},
            {"Aspect": "Uncertainty & Risk", "Conventional Lab CBR": "Direct physical measurement", "GeoCBR ML Framework": "90% Conformal Interval + SRI (0–100)"},
            {"Aspect": "Engineering Role", "Conventional Lab CBR": "Mandatory for final DPR / construction", "GeoCBR ML Framework": "Preliminary decision support & test optimization"},
        ]
    )
    st.dataframe(comp_df, use_container_width=True, hide_index=True)

st.markdown("#### Why an Intelligent CBR Prediction Framework?")
mot_cols = st.columns(4, gap="medium")
mot_pillars = [
    ("4-Day Soaking & Cost", "Conventional soaked CBR requires 96-hr immersion and heavy equipment, making dense borehole testing slow and costly."),
    ("Incomplete Site Data", "Preliminary investigations often lack full Proctor or Sieve suites; GeoCBR handles missing parameters without zero-filling."),
    ("Regional Soil Diversity", "Indian subgrades span Black Cotton, Lateritic, Alluvial, and Desert soils—requiring domain-aware modeling and OOD checks."),
    ("Reliability & Next Test", "Conformal intervals, SRI scoring, and TSS test ranking tell engineers both how certain a prediction is and which lab test to run next."),
]
for idx, (t, d) in enumerate(mot_pillars):
    with mot_cols[idx]:
        st.markdown(f'<div class="geo-card" style="min-height:140px;"><h4>{t}</h4><p>{d}</p></div>', unsafe_allow_html=True)


# =============================================================================
# 3. FRAMEWORK METHODOLOGY
# =============================================================================
st.markdown('<div id="methodology" class="geo-section-anchor"></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="geo-section-kicker">Closed-Loop Pipeline</div>
    <h2 class="geo-section-title">Framework Methodology</h2>
    <div class="geo-workflow-grid">
        <div class="geo-step-box"><div class="geo-step-num">01 · Input</div><div class="geo-step-title">Soil Properties</div><div class="geo-step-text">8-feature vector (LL, PL, PI, Fines, Sand, Gravel, MDD, OMC).</div></div>
        <div class="geo-step-box"><div class="geo-step-num">02 · Prep</div><div class="geo-step-title">Preprocessing</div><div class="geo-step-text">Median imputation, geotechnical ratios, StandardScaler.</div></div>
        <div class="geo-step-box"><div class="geo-step-num">03 · Train</div><div class="geo-step-title">5 ML Models</div><div class="geo-step-text">MLR, RF, SVR, XGBoost, and ANN with 5× experimental weight.</div></div>
        <div class="geo-step-box"><div class="geo-step-num">04 · Predict</div><div class="geo-step-title">CBR Prediction</div><div class="geo-step-text">Lowest-RMSE primary model predicts soaked CBR (%).</div></div>
        <div class="geo-step-box"><div class="geo-step-num">05 · Bounds</div><div class="geo-step-title">Conformal Uncertainty</div><div class="geo-step-text">Calibrated residual quantiles scaled by domain distance.</div></div>
        <div class="geo-step-box"><div class="geo-step-num">06 · Score</div><div class="geo-step-title">Soil Reliability Index</div><div class="geo-step-text">0–100 score from agreement, sharpness, and proximity.</div></div>
        <div class="geo-step-box"><div class="geo-step-num">07 · Optimize</div><div class="geo-step-title">Minimum-Test Engine</div><div class="geo-step-text">Ranks missing lab tests via TSS = ΔU / Burden.</div></div>
        <div class="geo-step-box"><div class="geo-step-num">08 · Loop</div><div class="geo-step-title">Updated Prediction</div><div class="geo-step-text">New lab inputs update CBR, intervals, and SRI.</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =============================================================================
# 4. INTERACTIVE CBR PREDICTION TOOL
# =============================================================================
st.markdown('<div id="prediction-tool" class="geo-section-anchor"></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="geo-section-kicker">Prediction Engine</div>
    <h2 class="geo-section-title">Interactive CBR Prediction Tool</h2>
    <p class="geo-section-desc">
        Enter available laboratory properties or load an illustrative Indian soil profile. Any test marked unavailable
        is scientifically median-imputed rather than zero-filled.
    </p>
    """,
    unsafe_allow_html=True,
)

profiles = get_illustrative_profiles()
ex_c1, ex_c2, ex_c3 = st.columns([2.4, 1.0, 1.0], gap="small")
with ex_c1:
    selected_profile_name = st.selectbox(
        "Illustrative Indian Soil Profiles",
        list(profiles.keys()),
        help="Illustrative geotechnical profiles for demonstration (not direct experimental records).",
    )
with ex_c2:
    st.write("")
    st.write("")
    if st.button("Load Example Soil", use_container_width=True):
        apply_profile_to_state(profiles[selected_profile_name])
        st.rerun()
with ex_c3:
    st.write("")
    st.write("")
    if st.button("Reset Inputs", use_container_width=True):
        reset_inputs_to_default()
        st.rerun()

pred_left, pred_right = st.columns([1.0, 1.15], gap="large")

with pred_left:
    with st.expander("Geographical & Domain Context", expanded=False):
        g1, g2 = st.columns(2)
        with g1:
            st.selectbox("Geographical Region", REGION_OPTIONS, key="inp_region")
            st.selectbox("Geological Soil Type", SOIL_TYPE_OPTIONS, key="inp_soil_type")
        with g2:
            st.selectbox("State", STATE_OPTIONS, key="inp_state")
            st.selectbox("USCS Classification", USCS_OPTIONS, key="inp_soil_classification")
        st.radio(
            "Calibration Domain",
            options=[1.0, 0.0],
            format_func=lambda x: "Experimental Lateritic (ASTM D1883-16)" if x == 1.0 else "Indian Regional Master (IS 2720-16)",
            horizontal=True,
            key="inp_is_experimental",
        )

    with st.expander("Grain-Size Distribution (Sieve Analysis)", expanded=True):
        st.checkbox("Mark Sieve Analysis as Unavailable", key="inp_sieve_unavail")
        if not st.session_state["inp_sieve_unavail"]:
            gs1, gs2, gs3 = st.columns(3)
            with gs1:
                st.number_input("Gravel (%)", 0.0, 100.0, step=1.0, key="inp_gravel_pct", help="> 4.75 mm")
            with gs2:
                st.number_input("Sand (%)", 0.0, 100.0, step=1.0, key="inp_sand_pct", help="0.075–4.75 mm")
            with gs3:
                st.number_input("Fines (%)", 0.0, 100.0, step=1.0, key="inp_fines_pct", help="< 75 µm")
            grain_sum = st.session_state["inp_gravel_pct"] + st.session_state["inp_sand_pct"] + st.session_state["inp_fines_pct"]
            if abs(grain_sum - 100.0) > 1.5:
                st.warning(f"Grain-size fractions sum to {grain_sum:.1f}% (must equal 100% ±1.5%).")
        else:
            st.caption("Sieve Analysis unavailable — Gravel, Sand, and Fines will be median-imputed.")

    with st.expander("Atterberg Limits & Plasticity", expanded=True):
        st.checkbox("Mark Atterberg Limits as Unavailable", key="inp_atterberg_unavail")
        if not st.session_state["inp_atterberg_unavail"]:
            st.checkbox("Non-Plastic (NP) Soil", key="inp_is_non_plastic")
            if st.session_state["inp_is_non_plastic"]:
                st.caption("Non-Plastic: LL = 0.0%, PL = 0.0%, PI = 0.0%.")
            else:
                at1, at2, at3 = st.columns(3)
                with at1:
                    st.number_input("Liquid Limit (%)", 0.0, 120.0, step=0.5, key="inp_LL")
                with at2:
                    st.number_input("Plastic Limit (%)", 0.0, 100.0, step=0.5, key="inp_PL")
                with at3:
                    calc_pi = st.session_state["inp_LL"] - st.session_state["inp_PL"]
                    st.metric("PI (%)", f"{max(0.0, calc_pi):.1f}%")
                if st.session_state["inp_LL"] < st.session_state["inp_PL"]:
                    st.error("Liquid Limit (LL) must be ≥ Plastic Limit (PL).")
        else:
            st.caption("Atterberg Limits unavailable — LL, PL, and PI will be median-imputed.")

    with st.expander("Compaction Characteristics (Proctor)", expanded=True):
        st.checkbox("Mark Proctor Compaction as Unavailable", key="inp_proctor_unavail")
        if not st.session_state["inp_proctor_unavail"]:
            pc1, pc2, pc3 = st.columns(3)
            with pc1:
                st.number_input("OMC (%)", 1.0, 50.0, step=0.2, key="inp_OMC")
            with pc2:
                st.number_input("MDD (g/cm³)", 1.0, 2.6, step=0.01, format="%.2f", key="inp_MDD")
            with pc3:
                st.selectbox("Method", ["Heavy", "Light"], key="inp_compaction_method")
        else:
            st.caption("Proctor Compaction unavailable — OMC and MDD will be median-imputed.")

    can_predict = True
    if not st.session_state["inp_sieve_unavail"]:
        gsum = st.session_state["inp_gravel_pct"] + st.session_state["inp_sand_pct"] + st.session_state["inp_fines_pct"]
        if abs(gsum - 100.0) > 1.5:
            can_predict = False
    if not st.session_state["inp_atterberg_unavail"] and not st.session_state["inp_is_non_plastic"]:
        if st.session_state["inp_LL"] < st.session_state["inp_PL"]:
            can_predict = False

    if st.button("Predict CBR", type="primary", use_container_width=True, disabled=not can_predict):
        payload = build_soil_payload_from_state()
        pred_res = run_prediction(bundle, payload)
        st.session_state["latest_soil_input"] = payload
        st.session_state["latest_prediction"] = pred_res
        st.session_state["closed_loop_soil"] = payload.copy()
        st.session_state["closed_loop_history"] = [
            {
                "Step": 1,
                "Label": "Initial Prediction",
                "Predicted_CBR": pred_res["predicted_cbr"],
                "Lower_90": pred_res["lower_bound_90"],
                "Upper_90": pred_res["upper_bound_90"],
                "PIW": pred_res["interval_width"],
                "SRI": pred_res["sri"],
                "Model_Std": pred_res["model_disagreement_std"],
            }
        ]

if st.session_state["latest_prediction"] is None:
    init_payload = build_soil_payload_from_state()
    init_pred = run_prediction(bundle, init_payload)
    st.session_state["latest_soil_input"] = init_payload
    st.session_state["latest_prediction"] = init_pred
    st.session_state["closed_loop_soil"] = init_payload.copy()
    st.session_state["closed_loop_history"] = [
        {
            "Step": 1,
            "Label": "Initial Prediction",
            "Predicted_CBR": init_pred["predicted_cbr"],
            "Lower_90": init_pred["lower_bound_90"],
            "Upper_90": init_pred["upper_bound_90"],
            "PIW": init_pred["interval_width"],
            "SRI": init_pred["sri"],
            "Model_Std": init_pred["model_disagreement_std"],
        }
    ]

curr_soil = st.session_state["latest_soil_input"]
curr_pred = st.session_state["latest_prediction"]

with pred_right:
    st.markdown(
        f"""
        <div class="geo-result-card">
            <div class="label">Predicted Soaked CBR · {curr_pred['primary_model']}</div>
            <div class="value">{curr_pred['predicted_cbr']:.2f}%</div>
            <div class="sub">
                90% Conformal Interval: <strong>[{curr_pred['lower_bound_90']:.2f}%, {curr_pred['upper_bound_90']:.2f}%]</strong>
                &nbsp;·&nbsp; Width: <strong>{curr_pred['interval_width']:.2f}%</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("SRI Score", f"{curr_pred['sri']:.1f} / 100")
    m2.metric("Lower (90%)", f"{curr_pred['lower_bound_90']:.2f}%")
    m3.metric("Upper (90%)", f"{curr_pred['upper_bound_90']:.2f}%")
    m4.metric("Model Std", f"{curr_pred['model_disagreement_std']:.2f}%")

    st.markdown(
        f"{sri_pill_html(curr_pred['sri'], curr_pred['reliability_classification'])} "
        f"&nbsp; Domain Distance: `{curr_pred['domain_distance']:.2f}`",
        unsafe_allow_html=True,
    )

    res_tab1, res_tab2 = st.tabs(["Interval & Engineering Interpretation", "5-Model Ensemble Comparison"])
    with res_tab1:
        fig_pi = go.Figure()
        fig_pi.add_trace(
            go.Scatter(
                x=[curr_pred["lower_bound_90"], curr_pred["upper_bound_90"]],
                y=["Soaked CBR (%)"] * 2,
                mode="lines+markers",
                line=dict(color="#0D9488", width=9),
                marker=dict(size=10, color="#0F172A"),
                name="90% Interval",
            )
        )
        fig_pi.add_trace(
            go.Scatter(
                x=[curr_pred["predicted_cbr"]],
                y=["Soaked CBR (%)"],
                mode="markers+text",
                marker=dict(size=14, color="#2563EB", symbol="diamond"),
                text=[f"{curr_pred['predicted_cbr']:.2f}%"],
                textposition="top center",
                name="Central CBR",
            )
        )
        fig_pi.update_layout(
            template="plotly_white",
            font=dict(color="#0F172A"),
            xaxis=dict(title="CBR (%)", tickfont=dict(color="#334155"), title_font=dict(color="#0F172A")),
            yaxis=dict(tickfont=dict(color="#334155")),
            height=180,
            margin=dict(l=15, r=15, t=25, b=30),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#F8FAFC",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#0F172A")),
        )
        st.plotly_chart(fig_pi, use_container_width=True)
        st.info(irc_subgrade_interpretation(curr_pred["predicted_cbr"]))

    with res_tab2:
        ind_df = pd.DataFrame(curr_pred["individual_models"]).sort_values("Predicted CBR (%)", ascending=True)
        fig_models = px.bar(
            ind_df,
            x="Predicted CBR (%)",
            y="Model",
            orientation="h",
            color="Role",
            color_discrete_map={"Primary Predictor": "#2563EB", "Ensemble Member": "#0D9488"},
            text="Predicted CBR (%)",
        )
        fig_models.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
        fig_models.update_layout(
            height=240,
            margin=dict(l=10, r=35, t=15, b=25),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#F8FAFC",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig_models, use_container_width=True)
        st.dataframe(ind_df.sort_values("Predicted CBR (%)", ascending=False), use_container_width=True, hide_index=True)

    curr_rec_for_pdf = run_test_recommendation(bundle, curr_soil)
    pdf_bytes = generate_prediction_pdf(curr_soil, curr_pred, curr_rec_for_pdf)
    st.download_button(
        label="Download Prediction Report (PDF)",
        data=pdf_bytes,
        file_name="GeoCBR_Prediction_Report.pdf",
        mime="application/pdf",
        use_container_width=True,
    )


# =============================================================================
# 5. CONFORMAL UNCERTAINTY & SOIL RELIABILITY INDEX
# =============================================================================
st.markdown('<div id="reliability-assessment" class="geo-section-anchor"></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="geo-section-kicker">Reliability Assessment</div>
    <h2 class="geo-section-title">How Certain Is This Prediction?</h2>
    <p class="geo-section-desc">
        Split conformal prediction bounds are combined with ensemble agreement and Mahalanobis domain proximity
        to compute the 0–100 Soil Reliability Index (SRI).
    </p>
    """,
    unsafe_allow_html=True,
)

unc_c1, unc_c2 = st.columns([1.0, 1.1], gap="large")
with unc_c1:
    sb = curr_pred["sri_breakdown"]
    fig_gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=curr_pred["sri"],
            number={"suffix": " / 100", "font": {"size": 30, "color": "#0F172A"}},
            title={"text": "Soil Reliability Index (SRI)", "font": {"size": 15, "color": "#0F172A"}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#0F172A"},
                "steps": [
                    {"range": [0, 55], "color": "#FEE2E2"},
                    {"range": [55, 75], "color": "#FEF3C7"},
                    {"range": [75, 100], "color": "#DCFCE7"},
                ],
                "threshold": {"line": {"color": "#2563EB", "width": 3}, "thickness": 0.75, "value": 75},
            },
        )
    )
    fig_gauge.update_layout(height=250, margin=dict(l=20, r=20, t=40, b=10), paper_bgcolor="#FFFFFF")
    st.plotly_chart(fig_gauge, use_container_width=True)

with unc_c2:
    comp_sri_df = pd.DataFrame(
        [
            {"SRI Component": "Model Agreement (100 − 12·Std)", "Score": f"{sb['agreement_score']}/100", "Weight": "35%"},
            {"SRI Component": "Interval Sharpness (100 − 2.5·PIW)", "Score": f"{sb['interval_sharpness_score']}/100", "Weight": "40%"},
            {"SRI Component": "Domain Proximity (100 − 10·Dist)", "Score": f"{sb['domain_proximity_score']}/100", "Weight": "25%"},
        ]
    )
    st.dataframe(comp_sri_df, use_container_width=True, hide_index=True)
    if curr_pred["domain_distance"] > 3.0:
        st.warning(f"Out-of-Distribution Alert: Domain distance = {curr_pred['domain_distance']:.2f} (> 3.0). Laboratory verification recommended.")
    st.caption(
        "Note: Nominal 90% conformal coverage depends on statistical exchangeability with the calibration set and does not "
        "guarantee coverage for every individual sample or unfamiliar region. SRI is a composite heuristic score, not a probability of safety."
    )


# =============================================================================
# 6. MINIMUM-TEST VERIFICATION ENGINE & CLOSED-LOOP SIMULATOR
# =============================================================================
st.markdown('<div id="test-recommendation" class="geo-section-anchor"></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="geo-section-kicker">Test Optimization &amp; Closed-Loop</div>
    <h2 class="geo-section-title">Which Laboratory Test Should You Perform Next?</h2>
    <p class="geo-section-desc">
        Rank missing laboratory tests by expected uncertainty reduction per unit cost, duration, and effort (TSS),
        and simulate closed-loop prediction updates as new test results arrive.
    </p>
    """,
    unsafe_allow_html=True,
)

mt_tab1, mt_tab2 = st.tabs(["Minimum-Test Recommendation (TSS)", "Closed-Loop Prediction Simulator"])

with mt_tab1:
    mt_left, mt_right = st.columns([1.0, 1.25], gap="large")
    with mt_left:
        done_sieve = st.checkbox("Sieve Analysis Completed", value=not st.session_state["inp_sieve_unavail"], key="mt_done_sieve")
        done_att = st.checkbox("Atterberg Limits Completed", value=not st.session_state["inp_atterberg_unavail"], key="mt_done_att")
        done_proc = st.checkbox("Proctor Compaction Completed", value=not st.session_state["inp_proctor_unavail"], key="mt_done_proc")

        w_alpha = st.slider("Cost Weight (α)", 0.0, 1.0, 0.40, 0.05)
        w_beta = st.slider("Duration Weight (β)", 0.0, 1.0, 0.35, 0.05)
        w_gamma = st.slider("Effort Weight (γ)", 0.0, 1.0, 0.25, 0.05)

        mt_payload = curr_soil.copy()
        if not done_sieve:
            mt_payload["gravel_pct"] = mt_payload["sand_pct"] = mt_payload["fines_pct"] = None
        else:
            mt_payload["gravel_pct"] = float(st.session_state["inp_gravel_pct"])
            mt_payload["sand_pct"] = float(st.session_state["inp_sand_pct"])
            mt_payload["fines_pct"] = float(st.session_state["inp_fines_pct"])

        if not done_att:
            mt_payload["LL"] = mt_payload["PL"] = mt_payload["PI"] = None
        else:
            if st.session_state["inp_is_non_plastic"]:
                mt_payload["LL"], mt_payload["PL"], mt_payload["PI"] = 0.0, 0.0, 0.0
            else:
                mt_payload["LL"] = float(st.session_state["inp_LL"])
                mt_payload["PL"] = float(st.session_state["inp_PL"])
                mt_payload["PI"] = round(max(0.0, mt_payload["LL"] - mt_payload["PL"]), 3)

        if not done_proc:
            mt_payload["MDD"] = mt_payload["OMC"] = None
        else:
            mt_payload["MDD"] = float(st.session_state["inp_MDD"])
            mt_payload["OMC"] = float(st.session_state["inp_OMC"])

        rec_res = run_test_recommendation(bundle, mt_payload, alpha=w_alpha, beta=w_beta, gamma=w_gamma)

    with mt_right:
        st.latex(r"\text{TSS}_i = \frac{\Delta U_i}{\alpha \cdot \widetilde{\text{Cost}}_i + \beta \cdot \widetilde{\text{Time}}_i + \gamma \cdot \widetilde{\text{Effort}}_i}")
        if rec_res["decision"] == "CONDUCT_ADDITIONAL_TEST" and rec_res["recommended_test"]:
            best = rec_res["recommended_test"]
            st.success(f"**Recommended Next Test (#1):** {best['test_name']} (TSS = {best['tss']:.3f}, Exp. ΔU = {best['expected_delta_u']:.3f} CBR %)")
            rank_rows = [
                {
                    "Rank": f"#{idx}",
                    "Laboratory Test": r["test_name"],
                    "Exp. ΔU": r["expected_delta_u"],
                    "Cost (1–5)": r["cost_rating"],
                    "Time (hr)": r["time_hr"],
                    "Effort (1–5)": r["effort_rating"],
                    "TSS": r["tss"],
                }
                for idx, r in enumerate(rec_res["candidate_rankings"], start=1)
            ]
            st.dataframe(pd.DataFrame(rank_rows), use_container_width=True, hide_index=True)
        else:
            st.info(rec_res["message"])

        st.markdown("##### Calibration-Set Virtual Missing-Variable Benchmark")
        v_df = benchmarks["virtual_exp_df"][["Test_Name", "Duration_Hours", "Expected_Delta_U_Reduction", "Test_Selection_Score_TSS"]].rename(
            columns={
                "Test_Name": "Candidate Test",
                "Duration_Hours": "Time (hr)",
                "Expected_Delta_U_Reduction": "Avg. ΔU (CBR %)",
                "Test_Selection_Score_TSS": "TSS",
            }
        )
        st.dataframe(v_df, use_container_width=True, hide_index=True)

        with st.expander("Assumed Costs, Simulated ΔU & Additional Tests Note"):
            st.caption("ΔU is simulated via the virtual missing-variable experiment on the calibration split; costs/times are assumed relative benchmarks.")
            for u in ADDITIONAL_UNSUPPORTED_TESTS:
                st.markdown(f"- **{u['test_name']}:** {u['reason']}")

with mt_tab2:
    cl_c1, cl_c2 = st.columns([1.0, 1.25], gap="large")
    with cl_c1:
        cl_test_to_add = st.selectbox(
            "Newly Completed Laboratory Test",
            ["Sieve Analysis (Gravel, Sand, Fines)", "Atterberg Limits (LL, PL, PI)", "Proctor Compaction (OMC, MDD)"],
            key="cl_test_select",
        )
        new_vals = {}
        if cl_test_to_add.startswith("Sieve"):
            n1, n2, n3 = st.columns(3)
            new_vals["gravel_pct"] = n1.number_input("Gravel (%)", 0.0, 100.0, 20.0, 1.0, key="cl_g")
            new_vals["sand_pct"] = n2.number_input("Sand (%)", 0.0, 100.0, 45.0, 1.0, key="cl_s")
            new_vals["fines_pct"] = n3.number_input("Fines (%)", 0.0, 100.0, 35.0, 1.0, key="cl_f")
        elif cl_test_to_add.startswith("Atterberg"):
            cl_np = st.checkbox("Non-Plastic (NP)", key="cl_np")
            if cl_np:
                new_vals["is_non_plastic"] = True
                new_vals["LL"], new_vals["PL"], new_vals["PI"] = 0.0, 0.0, 0.0
            else:
                a1, a2 = st.columns(2)
                ll_new = a1.number_input("LL (%)", 0.0, 120.0, 34.0, 0.5, key="cl_ll")
                pl_new = a2.number_input("PL (%)", 0.0, 100.0, 19.0, 0.5, key="cl_pl")
                new_vals["is_non_plastic"] = False
                new_vals["LL"], new_vals["PL"], new_vals["PI"] = ll_new, pl_new, round(max(0.0, ll_new - pl_new), 3)
        else:
            p1, p2 = st.columns(2)
            new_vals["OMC"] = p1.number_input("OMC (%)", 1.0, 50.0, 13.0, 0.2, key="cl_omc")
            new_vals["MDD"] = p2.number_input("MDD (g/cm³)", 1.0, 2.6, 2.05, 0.01, key="cl_mdd")

        b1, b2 = st.columns(2)
        if b1.button("Update Prediction", type="primary", use_container_width=True):
            cl_soil = (st.session_state["closed_loop_soil"] or curr_soil).copy()
            cl_soil.update(new_vals)
            updated_pred = run_prediction(bundle, cl_soil)
            st.session_state["closed_loop_soil"] = cl_soil
            st.session_state["closed_loop_history"].append(
                {
                    "Step": len(st.session_state["closed_loop_history"]) + 1,
                    "Label": f"After {cl_test_to_add.split('(')[0].strip()}",
                    "Predicted_CBR": updated_pred["predicted_cbr"],
                    "Lower_90": updated_pred["lower_bound_90"],
                    "Upper_90": updated_pred["upper_bound_90"],
                    "PIW": updated_pred["interval_width"],
                    "SRI": updated_pred["sri"],
                    "Model_Std": updated_pred["model_disagreement_std"],
                }
            )
        if b2.button("Reset Loop", use_container_width=True):
            st.session_state["closed_loop_soil"] = curr_soil.copy()
            st.session_state["closed_loop_history"] = [
                {
                    "Step": 1,
                    "Label": "Initial Prediction",
                    "Predicted_CBR": curr_pred["predicted_cbr"],
                    "Lower_90": curr_pred["lower_bound_90"],
                    "Upper_90": curr_pred["upper_bound_90"],
                    "PIW": curr_pred["interval_width"],
                    "SRI": curr_pred["sri"],
                    "Model_Std": curr_pred["model_disagreement_std"],
                }
            ]
        st.caption("Conditioning on new lab inputs updates the prediction without retraining model weights or recalibrating conformal quantiles.")

    with cl_c2:
        hist_df = pd.DataFrame(st.session_state["closed_loop_history"])
        if len(hist_df) >= 2:
            init_r, last_r = hist_df.iloc[0], hist_df.iloc[-1]
            comp_cl = pd.DataFrame(
                [
                    {"Metric": "Predicted CBR", "Initial": f"{init_r['Predicted_CBR']:.2f}%", "Updated": f"{last_r['Predicted_CBR']:.2f}%", "Delta": f"{last_r['Predicted_CBR'] - init_r['Predicted_CBR']:+.2f}%"},
                    {"Metric": "90% Interval", "Initial": f"[{init_r['Lower_90']:.2f}, {init_r['Upper_90']:.2f}]", "Updated": f"[{last_r['Lower_90']:.2f}, {last_r['Upper_90']:.2f}]", "Delta": f"PIW {last_r['PIW'] - init_r['PIW']:+.2f}%"},
                    {"Metric": "SRI Score", "Initial": f"{init_r['SRI']:.1f}", "Updated": f"{last_r['SRI']:.1f}", "Delta": f"{last_r['SRI'] - init_r['SRI']:+.1f}"},
                    {"Metric": "Model Std", "Initial": f"{init_r['Model_Std']:.2f}%", "Updated": f"{last_r['Model_Std']:.2f}%", "Delta": f"{last_r['Model_Std'] - init_r['Model_Std']:+.2f}%"},
                ]
            )
            st.dataframe(comp_cl, use_container_width=True, hide_index=True)

        fig_cl = go.Figure()
        fig_cl.add_trace(go.Scatter(x=hist_df["Label"], y=hist_df["Upper_90"], mode="lines", line=dict(width=0), showlegend=False))
        fig_cl.add_trace(go.Scatter(x=hist_df["Label"], y=hist_df["Lower_90"], mode="lines", fill="tonexty", fillcolor="rgba(13,148,136,0.16)", line=dict(width=0), name="90% Interval"))
        fig_cl.add_trace(go.Scatter(x=hist_df["Label"], y=hist_df["Predicted_CBR"], mode="lines+markers", line=dict(color="#0F172A", width=2.5), marker=dict(size=8, color="#2563EB"), name="Predicted CBR"))
        fig_cl.update_layout(height=230, margin=dict(l=10, r=10, t=20, b=25), paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
        st.plotly_chart(fig_cl, use_container_width=True)


# =============================================================================
# 7. MODEL PERFORMANCE & BENCHMARKING
# =============================================================================
st.markdown('<div id="model-performance" class="geo-section-anchor"></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="geo-section-kicker">Validation &amp; Benchmarking</div>
    <h2 class="geo-section-title">Model Performance &amp; Benchmarking</h2>
    <p class="geo-section-desc">
        Stratified 70% Train / 15% Calibration / 15% Independent Test metrics, 5-fold CV, and Leave-One-Region-Out validation,
        separating genuine ASTM D1883-16 experimental results from synthetic regional data.
    </p>
    """,
    unsafe_allow_html=True,
)

pt1, pt2, pt3, pt4 = st.tabs(["CV & Test Metrics", "Actual vs. Predicted & Residuals", "Feature Importance & Regional", "Conformal Coverage"])

with pt1:
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("##### 5-Fold Stratified Cross-Validation")
        st.dataframe(benchmarks["cv_df"], use_container_width=True, hide_index=True)
        st.markdown("##### Independent Test — Experimental Only (ASTM D1883-16)")
        st.dataframe(benchmarks["exp_metrics_df"], use_container_width=True, hide_index=True)
    with c2:
        st.markdown("##### Independent Test — Combined Dataset")
        st.dataframe(benchmarks["comb_metrics_df"], use_container_width=True, hide_index=True)
        fig_perf = px.bar(benchmarks["comb_metrics_df"], x="Model", y="RMSE", color="R2", color_continuous_scale="Teal", text="RMSE")
        fig_perf.update_layout(height=260, paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
        st.plotly_chart(fig_perf, use_container_width=True)

with pt2:
    ap_df = benchmarks["actual_pred_df"]
    ap1, ap2 = st.columns(2, gap="large")
    with ap1:
        fig_ap = px.scatter(
            ap_df, x="Actual_CBR", y="Predicted_CBR", color="Origin",
            color_discrete_map={"Experimental (ASTM D1883-16)": "#2563EB", "Synthetic (Indian Master)": "#0D9488"},
            title=f"Actual vs. Predicted ({uncertainty_engine.primary_model_name})", opacity=0.75,
        )
        max_v = max(float(ap_df["Actual_CBR"].max()), float(ap_df["Predicted_CBR"].max()))
        fig_ap.add_shape(type="line", x0=0, y0=0, x1=max_v, y1=max_v, line=dict(color="#0F172A", dash="dash"))
        fig_ap.update_layout(height=330, paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
        st.plotly_chart(fig_ap, use_container_width=True)
    with ap2:
        fig_res = px.histogram(
            ap_df, x="Residual", color="Origin", nbins=24, barmode="overlay",
            color_discrete_map={"Experimental (ASTM D1883-16)": "#2563EB", "Synthetic (Indian Master)": "#0D9488"},
            title="Residual Distribution",
        )
        fig_res.update_layout(height=330, paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
        st.plotly_chart(fig_res, use_container_width=True)

with pt3:
    fi1, fi2 = st.columns(2, gap="large")
    with fi1:
        fi_df = benchmarks["feature_importance_df"].head(10).sort_values("RF_Importance_Pct")
        fig_fi = px.bar(fi_df, x="RF_Importance_Pct", y="Feature", orientation="h", title="Top Feature Importances (RF, %)", color_discrete_sequence=["#0D9488"])
        fig_fi.update_layout(height=320, paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
        st.plotly_chart(fig_fi, use_container_width=True)
    with fi2:
        if not benchmarks["regional_df"].empty:
            fig_rp = px.bar(benchmarks["regional_df"], x="Region", y="RMSE", color="R2", title="Region-Wise Independent Test RMSE", color_continuous_scale="Blues")
            fig_rp.update_layout(height=320, paper_bgcolor="#FFFFFF", plot_bgcolor="#F8FAFC")
            st.plotly_chart(fig_rp, use_container_width=True)
    rs1, rs2 = st.columns(2, gap="large")
    with rs1:
        st.markdown("##### Soil-Class-Wise Performance")
        st.dataframe(benchmarks["soil_perf_df"], use_container_width=True, hide_index=True)
    with rs2:
        st.markdown("##### Leave-One-Region-Out (LORO) Validation")
        st.dataframe(benchmarks["loro_df"], use_container_width=True, hide_index=True)

with pt4:
    te = benchmarks["test_eval"]
    cm1, cm2, cm3 = st.columns(3)
    cm1.metric("Nominal Coverage Target", "90.0%")
    cm2.metric("Empirical Test Coverage", f"{te['empirical_coverage_pct']:.2f}%")
    cm3.metric("Mean Interval Width (MPIW)", f"{te['mean_prediction_interval_width']:.2f}%")
    st.dataframe(te["group_summary"].reset_index(), use_container_width=True, hide_index=True)


# =============================================================================
# 8. INDIAN SOIL DATASET EXPLORER
# =============================================================================
st.markdown('<div id="dataset" class="geo-section-anchor"></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="geo-section-kicker">Data Transparency</div>
    <h2 class="geo-section-title">Indian Soil Dataset Explorer</h2>
    <p class="geo-section-desc">
        Unified database of 149 genuine ASTM D1883-16 experimental lateritic specimens and 3,000 synthetic regional
        Indian soil profiles (<code>Indian_Soil_CBR_3000_Master.csv</code>).
    </p>
    """,
    unsafe_allow_html=True,
)

d1, d2, d3, d4 = st.columns(4)
d1.metric("Combined Rows", f"{len(df_combined):,}")
d2.metric("Genuine Experimental", f"{n_exp:,}")
d3.metric("Synthetic Master", f"{n_syn:,}")
d4.metric("States / Missing in Master", f"{df_master['Representative_State'].nunique() if not df_master.empty else 1} / {int(df_master.isna().sum().sum()) if not df_master.empty else 0:,}")

df_view = df_combined.copy()
df_view["Macro_Region"] = df_view["geographical_region"].astype(str).apply(lambda s: s.split("(")[0].strip())
df_view["Data_Origin"] = np.where(df_view["is_experimental"] == 1, "Experimental (149)", "Synthetic (3,000)")

fc1, fc2, fc3, fc4 = st.columns(4)
sel_origin = fc1.multiselect("Origin", ["Experimental (149)", "Synthetic (3,000)"], default=["Experimental (149)", "Synthetic (3,000)"])
sel_reg = fc2.multiselect("Region", sorted(df_view["Macro_Region"].unique()), default=[])
sel_soil = fc3.multiselect("Soil Class", sorted(df_view["soil_domain"].unique()), default=[])
cbr_min, cbr_max = float(df_view["CBR"].min()), float(df_view["CBR"].max())
sel_cbr = fc4.slider("CBR Range (%)", cbr_min, cbr_max, (cbr_min, cbr_max))

filtered_df = df_view[df_view["Data_Origin"].isin(sel_origin) & (df_view["CBR"] >= sel_cbr[0]) & (df_view["CBR"] <= sel_cbr[1])]
if sel_reg:
    filtered_df = filtered_df[filtered_df["Macro_Region"].isin(sel_reg)]
if sel_soil:
    filtered_df = filtered_df[filtered_df["soil_domain"].isin(sel_soil)]

vt1, vt2, vt3 = st.tabs(["Distributions", "Property Relationships", "Correlation Heatmap"])
with vt1:
    v1, v2 = st.columns(2)
    reg_counts = filtered_df["Macro_Region"].value_counts().reset_index()
    reg_counts.columns = ["Region", "Count"]
    v1.plotly_chart(px.bar(reg_counts, x="Region", y="Count", title="Region-Wise Distribution", color_discrete_sequence=["#0F172A"]), use_container_width=True)
    v2.plotly_chart(px.histogram(filtered_df, x="CBR", color="Data_Origin", nbins=28, title="Soaked CBR (%) Distribution", color_discrete_map={"Experimental (149)": "#2563EB", "Synthetic (3,000)": "#0D9488"}), use_container_width=True)

with vt2:
    sc1, sc2 = st.columns(2)
    sc1.plotly_chart(px.scatter(filtered_df, x="PI", y="CBR", color="Data_Origin", opacity=0.6, title="PI vs. Soaked CBR (%)", color_discrete_map={"Experimental (149)": "#2563EB", "Synthetic (3,000)": "#0D9488"}), use_container_width=True)
    sc2.plotly_chart(px.scatter(filtered_df, x="MDD", y="CBR", color="Data_Origin", opacity=0.6, title="MDD vs. Soaked CBR (%)", color_discrete_map={"Experimental (149)": "#2563EB", "Synthetic (3,000)": "#0D9488"}), use_container_width=True)

with vt3:
    corr_cols = ["LL", "PL", "PI", "fines_pct", "sand_pct", "gravel_pct", "MDD", "OMC", "CBR"]
    st.plotly_chart(px.imshow(filtered_df[corr_cols].corr(), text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1, title="Feature Correlation Matrix"), use_container_width=True)

st.dataframe(filtered_df.head(500), use_container_width=True, height=280)

dl1, dl2 = st.columns(2)
dl1.download_button("Download Filtered CSV", data=filtered_df.to_csv(index=False).encode("utf-8"), file_name="GeoCBR_Filtered_Dataset.csv", mime="text/csv", use_container_width=True)
xlsx_buf = io.BytesIO()
with pd.ExcelWriter(xlsx_buf, engine="openpyxl") as writer:
    filtered_df.to_excel(writer, index=False, sheet_name="GeoCBR_Dataset")
dl2.download_button("Download Filtered Excel", data=xlsx_buf.getvalue(), file_name="GeoCBR_Filtered_Dataset.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)


# =============================================================================
# 9. ABOUT PROJECT
# =============================================================================
st.markdown('<div id="about-project" class="geo-section-anchor"></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="geo-section-kicker">Project &amp; Attribution</div>
    <h2 class="geo-section-title">About GeoCBR Intelligence</h2>
    """,
    unsafe_allow_html=True,
)
ab1, ab2 = st.columns(2, gap="large")
with ab1:
    st.markdown(
        """
        <div class="geo-card">
            <h4>Developer &amp; Academic Details</h4>
            <p>
                <strong>Developer:</strong> Aditya Kumar Soni (Roll No: 23114007)<br/>
                <strong>Department:</strong> Civil Engineering, National Institute of Technology Raipur<br/>
                <strong>Project:</strong> B.Tech Final Year Project
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with ab2:
    st.markdown(
        """
        <div class="geo-card">
            <h4>References &amp; Stack</h4>
            <p>
                <strong>Experimental Benchmark:</strong> Nagaraju et al. (2023), <em>Buildings</em> 13(1), 255 (149 ASTM D1883-16 specimens).<br/>
                <strong>Stack:</strong> Streamlit · Python · HTML/CSS · Plotly · Pandas · NumPy · Scikit-learn · XGBoost · Joblib · ReportLab.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
