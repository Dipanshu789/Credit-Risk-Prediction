from __future__ import annotations

from pathlib import Path
import joblib
import yaml
import streamlit as st


BASE_DIR = Path(__file__).resolve().parents[2]


@st.cache_resource
def load_model():
    return joblib.load(BASE_DIR / "models" / "saved" / "best_model.pkl")


@st.cache_resource
def load_scaler():
    return joblib.load(BASE_DIR / "models" / "scalers" / "scaler.pkl")


@st.cache_resource
def load_shap_explainer():
    return joblib.load(BASE_DIR / "models" / "saved" / "shap_explainer.pkl")


@st.cache_data
def load_config() -> dict:
    config_path = BASE_DIR / "config" / "config.yaml"
    raw = config_path.read_text(encoding="utf-8")
    try:
        config = yaml.safe_load(raw)
    except yaml.YAMLError:
        try:
            config = yaml.load(raw, Loader=yaml.FullLoader)
        except yaml.YAMLError:
            config = yaml.unsafe_load(raw)
    if config is None:
        config = {}

    ui_metrics = config.get("ui_metrics", {})
    model_meta = config.get("model_meta", {})

    try:
        auc = config.get("best_model", {}).get("roc_auc", None)
        if auc is not None:
            ui_metrics.setdefault("auc", float(auc))
    except (TypeError, ValueError):
        pass

    config["ui_metrics"] = ui_metrics
    config["model_meta"] = model_meta
    return config
