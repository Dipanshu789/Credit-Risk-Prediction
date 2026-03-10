from __future__ import annotations

import io

import pandas as pd
import streamlit as st

from components.css import inject_css
from components.charts import pie_risk_distribution, score_histogram
from components.sidebar import render_sidebar
from utils.feature_pipeline import required_input_columns
from utils.loader import load_config
from utils.predict import predict_batch


st.set_page_config(page_title="Batch Assessment", page_icon="◆", layout="wide")

inject_css()
config = load_config()
render_sidebar(config, default_page="Batch Assessment")

st.markdown('<div class="section-header">[ BATCH ASSESSMENT ]</div>', unsafe_allow_html=True)

required_cols = required_input_columns()

template_df = pd.DataFrame(columns=required_cols)
template_csv = template_df.to_csv(index=False).encode("utf-8")

upload = st.file_uploader("Upload CSV", type=["csv"], accept_multiple_files=False)

st.download_button(
    "⬇ DOWNLOAD TEMPLATE CSV",
    data=template_csv,
    file_name="credit_risk_template.csv",
    mime="text/csv",
)

st.markdown("<div style='color:#4A4A6A;'>Max 10,000 applicants per batch</div>", unsafe_allow_html=True)

if upload:
    df = pd.read_csv(upload)
    st.dataframe(df.head(5), use_container_width=True)

    missing = [col for col in required_cols if col not in df.columns]

    for col in required_cols:
        ok = "✓" if col in df.columns else "✗"
        color = "#00FF9F" if col in df.columns else "#FF3B5C"
        st.markdown(f"<div style='color:{color}; font-size:0.8rem;'>{ok} {col}</div>", unsafe_allow_html=True)

    run = st.button("▶ RUN BATCH ANALYSIS", type="primary")
    if run:
        if missing:
            st.error(f"Missing columns: {', '.join(missing)}")
            st.stop()
        if len(df) > 10000:
            st.error("Batch limit exceeded. Max 10,000 rows.")
            st.stop()

        with st.spinner("[ ANALYZING... ]"):
            try:
                results = predict_batch(df)
                st.session_state["batch_results"] = results
            except Exception as exc:
                st.error(f"Batch prediction failed: {exc}")
                st.stop()

results = st.session_state.get("batch_results")
if results is not None:
    total = len(results)
    counts = results["risk_band"].value_counts()
    low = counts.get("Low", 0)
    med = counts.get("Medium", 0)
    high = counts.get("High", 0)

    st.markdown(
        f"<div class='card-outline'>Total: {total} | Low: {low} ({low/total:.0%}) | Medium: {med} ({med/total:.0%}) | High: {high} ({high/total:.0%})</div>",
        unsafe_allow_html=True,
    )

    def color_band(val):
        if val == "Low":
            return "background-color: rgba(0,255,159,0.15); color:#00FF9F"
        if val == "Medium":
            return "background-color: rgba(255,182,39,0.15); color:#FFB627"
        return "background-color: rgba(255,59,92,0.15); color:#FF3B5C"

    styled = results.style.applymap(color_band, subset=["risk_band"])
    st.dataframe(styled, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(pie_risk_distribution(results), use_container_width=True)
    with col2:
        st.plotly_chart(score_histogram(results), use_container_width=True)

    csv_bytes = results.to_csv(index=False).encode("utf-8")
    st.download_button("⬇ DOWNLOAD RESULTS", data=csv_bytes, file_name="batch_results.csv", mime="text/csv")

    report = io.StringIO()
    report.write("Credit Risk Batch Report\n")
    report.write(f"Total: {total}\nLow: {low}\nMedium: {med}\nHigh: {high}\n")
    st.download_button("⬇ DOWNLOAD REPORT", data=report.getvalue().encode("utf-8"), file_name="batch_report.txt", mime="text/plain")
