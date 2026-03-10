from __future__ import annotations

import streamlit as st


def render_sidebar(config: dict, default_page: str = "Single Assessment") -> str:
    st.sidebar.markdown(
        """
        <div class="sidebar-card corner-art">
            <div class="sidebar-title">◆ CREDIT RISK ENGINE v1.0</div>
            <div style="margin-top:6px; color:#4A4A6A;">\n /\n/  \\n\\__/\n</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    nav = st.sidebar.radio(
        "Navigation",
        ["Home", "Single Assessment", "Batch Assessment", "Model Insights"],
        index=["Home", "Single Assessment", "Batch Assessment", "Model Insights"].index(default_page),
    )

    if nav != default_page:
        page_map = {
            "Home": "app.py",
            "Single Assessment": "pages/2_🔍_Single_Assessment.py",
            "Batch Assessment": "pages/3_📊_Batch_Assessment.py",
            "Model Insights": "pages/4_🧠_Model_Insights.py",
        }
        st.switch_page(page_map[nav])

    model_meta = config.get("model_meta", {})
    last_trained = model_meta.get("last_trained", "N/A")
    features = model_meta.get("features", "N/A")
    threshold = model_meta.get("threshold", "N/A")

    st.sidebar.markdown(
        """
        <div class="sidebar-card">
            <div class="sidebar-title">[ MODEL STATUS ]</div>
            <div style="margin-top:10px;">
                <span class="blink-dot"></span><span style="color:#00FF9F;">ACTIVE</span>
            </div>
            <div style="margin-top:8px; font-size:0.82rem; color:#4A4A6A;">Model: XGBoost v2.0</div>
            <div style="font-size:0.82rem; color:#4A4A6A;">Last Trained: {last_trained}</div>
            <div style="font-size:0.82rem; color:#4A4A6A;">Features: {features}</div>
            <div style="font-size:0.82rem; color:#4A4A6A;">Threshold: {threshold}</div>
        </div>
        """.format(last_trained=last_trained, features=features, threshold=threshold),
        unsafe_allow_html=True,
    )

    st.sidebar.markdown(
        """
        <div style="margin-top:20px; font-size:0.75rem; color:#4A4A6A;">
            Predictions are for analytical purposes only.<br/>
            Built with care.
        </div>
        """,
        unsafe_allow_html=True,
    )

    return nav
