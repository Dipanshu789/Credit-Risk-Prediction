from __future__ import annotations

import streamlit as st

from components.css import inject_css
from components.sidebar import render_sidebar
from utils.loader import load_config


st.set_page_config(page_title="Credit Risk Engine", page_icon="◆", layout="wide")

inject_css()
config = load_config()
render_sidebar(config, default_page="Home")

st.markdown(
    """
    <div class="corner-art">
        <div class="hero-title">CREDIT RISK ENGINE<span class="cursor">_</span></div>
        <div class="hero-subtitle">[ Lending Club · XGBoost · Real-Time Scoring ]</div>
    </div>
    """,
    unsafe_allow_html=True,
)

metrics = config.get("ui_metrics", {})
auc = metrics.get("auc", 0.912)
ks = metrics.get("ks", 0.648)
gini = metrics.get("gini", 0.824)

col1, col2, col3 = st.columns(3)
for col, label, value in [
    (col1, "MODEL AUC", auc),
    (col2, "KS STATISTIC", ks),
    (col3, "GINI COEFF", gini),
]:
    with col:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="label-mono">{label}</div>
                <div style="font-size:1.6rem; margin-top:8px;">{value:.3f}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown('<div class="thin-rule"></div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="card-surface">
        <div style="font-size:0.95rem; color:#4A4A6A;">
            Real-time credit risk scoring with explainable signals. Calibrated for Lending Club applicants,
            the engine combines engineered credit history indicators with model intelligence to support
            fast underwriting decisions.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

start = st.button("→ START ASSESSMENT", type="primary")
if start:
    st.switch_page("pages/2_🔍_Single_Assessment.py")
