from __future__ import annotations

import time

import numpy as np
import streamlit as st

from components.css import inject_css
from components.gauge import build_risk_gauge
from components.shap_plots import shap_bar_chart, shap_waterfall_plot, top_positive_negative
from components.sidebar import render_sidebar
from utils.loader import load_config, load_shap_explainer
from utils.predict import predict_single


st.set_page_config(page_title="Single Assessment", page_icon="◆", layout="wide")

inject_css()
config = load_config()
render_sidebar(config, default_page="Single Assessment")

USD_TO_INR = 83.0

def usd_to_inr(value: float) -> float:
    return value * USD_TO_INR

def inr_to_usd(value: float) -> float:
    return value / USD_TO_INR

st.markdown('<div class="section-header">[ APPLICANT PROFILE ]</div>', unsafe_allow_html=True)

left, right = st.columns([0.52, 0.48], gap="large")

with left:
    with st.form("risk_form"):
        with st.expander("LOAN DETAILS", expanded=True):
            loan_amnt_inr = st.slider("Loan Amount (INR)", 83000, 3320000, 1245000, 41500)
            term = st.radio("Loan Term", ["36 months", "60 months"], horizontal=True)
            purpose = st.selectbox(
                "Loan Purpose",
                [
                    "debt_consolidation",
                    "credit_card",
                    "home_improvement",
                    "small_business",
                    "major_purchase",
                    "medical",
                    "other",
                ],
            )
            int_rate = st.slider("Interest Rate (%)", 5.0, 30.0, 14.5, 0.1)
            installment_inr = st.number_input("Installment (INR)", min_value=0.0, value=usd_to_inr(450.0), step=500.0)

        with st.expander("BORROWER FINANCIALS", expanded=False):
            annual_inc_inr = st.slider("Annual Income (INR)", 100000, 400000, 250000, 5000)
            dti = st.slider("Debt-to-Income Ratio (%)", 0.0, 40.0, 22.3, 0.1)
            emp_length = st.selectbox(
                "Employment Length",
                ["< 1 year"] + [f"{i} years" for i in range(1, 10)] + ["10+ years"],
            )
            home_ownership = st.radio("Home Ownership", ["RENT", "OWN", "MORTGAGE"], horizontal=True)
            verification_status = st.selectbox(
                "Verification Status",
                ["Not Verified", "Verified", "Source Verified"],
            )

        with st.expander("CREDIT HISTORY", expanded=False):
            grade = st.selectbox("Loan Grade", list("ABCDEFG"))
            sub_grade_options = [f"{grade}{i}" for i in range(1, 6)]
            sub_grade = st.selectbox("Sub Grade", sub_grade_options)
            revol_util = st.slider("Revolving Utilization (%)", 0.0, 100.0, 35.0, 0.1)
            revol_bal_inr = st.number_input("Revolving Balance (INR)", min_value=0.0, value=usd_to_inr(9000.0), step=5000.0)
            open_acc = st.slider("Open Accounts", 0, 40, 12)
            total_acc = st.slider("Total Accounts", 0, 60, 25)
            pub_rec = st.slider("Derogatory Public Records", 0, 5, 0)
            credit_history_years = st.slider("Credit History Length (years)", 1, 40, 12)

        submitted = st.form_submit_button("▶ ANALYZE CREDIT RISK", type="primary")

with right:
    if submitted:
        with st.spinner("[ PROCESSING... ]"):
            input_payload = {
                "loan_amnt": inr_to_usd(loan_amnt_inr),
                "term": term,
                "purpose": purpose,
                "int_rate": int_rate,
                "installment": inr_to_usd(installment_inr),
                "annual_inc": inr_to_usd(annual_inc_inr),
                "dti": dti,
                "emp_length": emp_length,
                "home_ownership": home_ownership,
                "verification_status": verification_status,
                "grade": grade,
                "sub_grade": sub_grade,
                "revol_util": revol_util,
                "revol_bal": inr_to_usd(revol_bal_inr),
                "open_acc": open_acc,
                "total_acc": total_acc,
                "pub_rec": pub_rec,
                "credit_history_years": credit_history_years,
            }
            try:
                result = predict_single(input_payload)
                st.session_state["last_result"] = result
                st.session_state["last_input"] = input_payload
            except Exception as exc:
                st.error(f"Prediction failed: {exc}")
                st.stop()

    result = st.session_state.get("last_result")
    input_payload = st.session_state.get("last_input")

    if result:
        prob = result["prob"]
        score = result["score"]
        band = result["band"]

        gauge_slot = st.empty()
        for step in np.linspace(0, score, 30):
            gauge_slot.plotly_chart(build_risk_gauge(int(step)), use_container_width=True)
            time.sleep(0.02)

        band_class = "badge-low" if band == "Low" else "badge-mid" if band == "Medium" else "badge-high"
        band_color = "#00FF9F" if band == "Low" else "#FFB627" if band == "Medium" else "#FF3B5C"
        rec_text = {
            "Low": "✓ APPROVE — Standard terms",
            "Medium": "⚠ REVIEW — Consider higher rate or collateral",
            "High": "✗ DECLINE — Exceeds risk threshold",
        }[band]

        st.markdown(
            f"""
            <div class="risk-box">
                <div class="title {band_class}">◆ {band.upper()} RISK</div>
                <div style="margin-top:8px; color:#4A4A6A;">{prob*100:.1f}% probability of default</div>
                <div style="margin-top:8px;">{rec_text}</div>
                <div class="conf-bar"><div class="fill" style="width:{prob*100:.1f}%; background:{band_color};"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="section-header">[ KEY RISK DRIVERS ]</div>', unsafe_allow_html=True)
        shap_values = result["shap_values"]
        feature_names = result["features"].columns.tolist()

        pos, neg = top_positive_negative(feature_names, shap_values)
        display_map = {
            "grade_WOE": f"Loan Grade ({grade})",
            "sub_grade_WOE": f"Sub Grade ({sub_grade})",
            "purpose_WOE": f"Purpose ({purpose})",
            "home_ownership_WOE": f"Home Ownership ({home_ownership})",
            "verification_status_WOE": f"Verification ({verification_status})",
            "open_acc": f"Open Accounts ({open_acc})",
            "feature_3": "Feature 3 (model proxy)",
        }

        for name, value in pos.items():
            st.markdown(
                f"<div class='card-outline' style='color:#FF3B5C;'>↑ {display_map.get(name, name)} {value:+.3f}</div>",
                unsafe_allow_html=True,
            )
        for name, value in neg.items():
            st.markdown(
                f"<div class='card-outline' style='color:#00FF9F;'>↓ {display_map.get(name, name)} {value:+.3f}</div>",
                unsafe_allow_html=True,
            )

        st.plotly_chart(shap_bar_chart([display_map.get(f, f) for f in feature_names], shap_values), use_container_width=True)
        explainer = load_shap_explainer()
        waterfall_fig = shap_waterfall_plot(explainer, result["scaled"], feature_names)
        st.pyplot(waterfall_fig, clear_figure=True)

        st.markdown('<div class="section-header">[ APPLICANT SUMMARY ]</div>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="card-surface">
                <div class="data-grid">
                    <div class="label">LOAN AMT</div><div class="value">₹{loan_amnt_inr:,.0f}</div>
                    <div class="label">INT RATE</div><div class="value">{int_rate:.1f}%</div>
                    <div class="label">DTI</div><div class="value">{dti:.1f}%</div>
                    <div class="label">GRADE</div><div class="value">{grade}</div>
                    <div class="label">INCOME</div><div class="value">₹{annual_inc_inr:,.0f}</div>
                    <div class="label">EMPLOYMENT</div><div class="value">{emp_length}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="card-surface scanline" style="margin-top:40px;">
                <div class="label-mono">[ WAITING FOR INPUT ]</div>
                <div style="margin-top:10px; color:#4A4A6A;">Run an assessment to see the risk signal.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
