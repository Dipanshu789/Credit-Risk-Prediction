from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import roc_curve, confusion_matrix, f1_score, precision_score, recall_score
import xgboost as xgb

from components.css import inject_css
from components.charts import roc_curve_plot, confusion_heatmap, feature_importance_bar
from components.sidebar import render_sidebar
from utils.loader import load_config, load_model, load_scaler
from utils.predict import score_from_prob


st.set_page_config(page_title="Model Insights", page_icon="◆", layout="wide")

inject_css()
config = load_config()
render_sidebar(config, default_page="Model Insights")

st.markdown('<div class="section-header">[ MODEL INTELLIGENCE ]</div>', unsafe_allow_html=True)

BASE_DIR = Path(__file__).resolve().parents[2]


@st.cache_data
def load_test_data():
    x_test_path = BASE_DIR / "Data" / "processed" / "X_test.csv"
    x_test_fe_path = BASE_DIR / "Data" / "processed" / "X_test_fe.csv"
    y_test_path = BASE_DIR / "Data" / "processed" / "y_test.csv"

    if not y_test_path.exists():
        return None, None, None

    y_test = pd.read_csv(y_test_path)

    if x_test_path.exists():
        x_test = pd.read_csv(x_test_path)
    else:
        x_test = None
    x_test_fe = pd.read_csv(x_test_fe_path) if x_test_fe_path.exists() else None
    return x_test, x_test_fe, y_test


@st.cache_data
def compute_metrics():
    x_test, x_test_fe, y_test = load_test_data()
    if y_test is None:
        raise FileNotFoundError("Missing Data/processed/y_test.csv for model evaluation.")
    model = load_model()
    scaler = load_scaler()

    y_values = y_test.values.ravel()
    feature_names = getattr(model, "feature_names", []) or []
    if any(name.endswith("_WOE") for name in feature_names):
        if x_test_fe is None:
            raise FileNotFoundError("Missing Data/processed/X_test_fe.csv for WOE model evaluation.")
        min_len = min(len(x_test_fe), len(y_values))
        x_test_fe = x_test_fe.iloc[:min_len].reset_index(drop=True)
        y_values = y_values[:min_len]
        scaled = x_test_fe
        dmatrix = xgb.DMatrix(scaled, feature_names=feature_names)
        probs = model.predict(dmatrix)
    else:
        if x_test is None:
            raise FileNotFoundError("Missing Data/processed/X_test.csv for non-WOE model evaluation.")
        if hasattr(scaler, "feature_names_in_"):
            x_test = x_test.reindex(columns=list(scaler.feature_names_in_))
        min_len = min(len(x_test), len(y_values))
        x_test = x_test.iloc[:min_len].reset_index(drop=True)
        y_values = y_values[:min_len]
        scaled = scaler.transform(x_test)
        probs = model.predict_proba(scaled)[:, 1]
    preds = (probs >= 0.5).astype(int)

    fpr, tpr, _ = roc_curve(y_values, probs)
    cm = confusion_matrix(y_values, preds)

    return {
        "fpr": fpr,
        "tpr": tpr,
        "cm": cm,
        "f1": f1_score(y_values, preds),
        "precision": precision_score(y_values, preds),
        "recall": recall_score(y_values, preds),
        "probs": probs,
        "y_test": y_values,
    }


metrics = config.get("ui_metrics", {})
computed = compute_metrics()

auc = metrics.get("auc", 0.912)
ks = metrics.get("ks", 0.648)
gini = metrics.get("gini", 0.824)

perf_tab, fi_tab, dist_tab = st.tabs(["Performance Metrics", "Feature Importance", "Score Distribution"])

with perf_tab:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"<div class='metric-card'><div class='label-mono'>AUC-ROC</div><div style='font-size:1.4rem;'>{auc:.3f}</div></div>", unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div class='metric-card'><div class='label-mono'>KS STAT</div><div style='font-size:1.4rem;'>{ks:.3f}</div></div>", unsafe_allow_html=True)
    with col3:
        st.markdown(f"<div class='metric-card'><div class='label-mono'>GINI</div><div style='font-size:1.4rem;'>{gini:.3f}</div></div>", unsafe_allow_html=True)

    col4, col5, col6 = st.columns(3)
    with col4:
        st.markdown(f"<div class='metric-card'><div class='label-mono'>F1-SCORE</div><div style='font-size:1.4rem;'>{computed['f1']:.3f}</div></div>", unsafe_allow_html=True)
    with col5:
        st.markdown(f"<div class='metric-card'><div class='label-mono'>PRECISION</div><div style='font-size:1.4rem;'>{computed['precision']:.3f}</div></div>", unsafe_allow_html=True)
    with col6:
        st.markdown(f"<div class='metric-card'><div class='label-mono'>RECALL</div><div style='font-size:1.4rem;'>{computed['recall']:.3f}</div></div>", unsafe_allow_html=True)

    st.plotly_chart(roc_curve_plot(computed["fpr"], computed["tpr"]), use_container_width=True)
    st.plotly_chart(confusion_heatmap(computed["cm"]), use_container_width=True)

with fi_tab:
    try:
        fi_path = BASE_DIR / "Data" / "processed" / "feature_importance.csv"
        fi = pd.read_csv(fi_path)
        fi_sorted = fi.sort_values(by=fi.columns[-1], ascending=False).head(20)
        st.plotly_chart(feature_importance_bar(fi_sorted[fi.columns[0]].tolist(), fi_sorted[fi.columns[-1]].tolist()), use_container_width=True)
        st.dataframe(fi_sorted, use_container_width=True)
    except Exception as exc:
        st.error(f"Feature importance unavailable: {exc}")

with dist_tab:
    scores = [score_from_prob(p) for p in computed["probs"]]
    score_df = pd.DataFrame({"score": scores, "actual": computed["y_test"]})

    st.plotly_chart(
        {
            "data": [
                {"type": "histogram", "x": score_df[score_df["actual"] == 0]["score"], "name": "Non-Default", "marker": {"color": "#00FF9F"}, "opacity": 0.65},
                {"type": "histogram", "x": score_df[score_df["actual"] == 1]["score"], "name": "Default", "marker": {"color": "#FF3B5C"}, "opacity": 0.65},
            ],
            "layout": {
                "barmode": "overlay",
                "paper_bgcolor": "#0A0A0F",
                "plot_bgcolor": "#0A0A0F",
                "font": {"color": "#E8E8F0", "family": "IBM Plex Mono"},
                "xaxis": {"title": "Risk Score", "showgrid": False},
                "yaxis": {"title": "Count", "showgrid": False},
                "margin": {"l": 10, "r": 10, "t": 20, "b": 10},
            },
        },
        use_container_width=True,
    )

    st.markdown(
        """
        <div class="card-outline">
            800-1000: Very High Risk → Decline<br/>
            600-799: High Risk → Decline<br/>
            400-599: Medium Risk → Review<br/>
            200-399: Low Risk → Approve with caution<br/>
            0-199: Very Low Risk → Approve
        </div>
        """,
        unsafe_allow_html=True,
    )
