from __future__ import annotations

import numpy as np
import pandas as pd
import xgboost as xgb

from .feature_pipeline import engineer_features, engineer_features_woe
from .loader import load_model, load_scaler, load_shap_explainer


def get_risk_band(score: int) -> str:
    if score >= 700:
        return "Low"
    if score >= 400:
        return "Medium"
    return "High"


def score_from_prob(prob: float) -> int:
    return int(max(0, min(1000, round((1 - prob) * 1000))))


def _model_expects_woe(model) -> bool:
    return any(name.endswith("_WOE") for name in getattr(model, "feature_names", []) or [])


def _predict_proba(model, features: pd.DataFrame) -> np.ndarray:
    if hasattr(model, "predict_proba"):
        return model.predict_proba(features)[:, 1]
    feature_names = getattr(model, "feature_names", None)
    dmatrix = xgb.DMatrix(features, feature_names=feature_names)
    return model.predict(dmatrix)


def predict_single(input_dict: dict) -> dict:
    model = load_model()
    scaler = load_scaler()
    explainer = load_shap_explainer()

    if _model_expects_woe(model):
        features = engineer_features_woe(input_dict)
        feature_names = list(getattr(model, "feature_names", []) or [])
        if feature_names:
            features = features.reindex(columns=feature_names)
        scaled = features
    else:
        features = engineer_features(input_dict)
        if hasattr(scaler, "feature_names_in_"):
            features = features.reindex(columns=list(scaler.feature_names_in_))
        scaled = scaler.transform(features)

    prob = float(_predict_proba(model, scaled)[0])
    score = score_from_prob(prob)
    band = get_risk_band(score)

    shap_input = scaled if isinstance(scaled, pd.DataFrame) else features
    shap_values = explainer.shap_values(shap_input)
    if isinstance(shap_values, list):
        shap_values = shap_values[1]
    shap_values = np.array(shap_values)[0]

    return {
        "prob": prob,
        "score": score,
        "band": band,
        "shap_values": shap_values,
        "features": features,
        "scaled": scaled,
    }


def predict_batch(df: pd.DataFrame) -> pd.DataFrame:
    model = load_model()
    scaler = load_scaler()

    if _model_expects_woe(model):
        engineered = pd.concat([engineer_features_woe(row) for _, row in df.iterrows()], ignore_index=True)
        feature_names = list(getattr(model, "feature_names", []) or [])
        if feature_names:
            engineered = engineered.reindex(columns=feature_names)
        scaled = engineered
    else:
        engineered = pd.concat([engineer_features(row) for _, row in df.iterrows()], ignore_index=True)
        if hasattr(scaler, "feature_names_in_"):
            engineered = engineered.reindex(columns=list(scaler.feature_names_in_))
        scaled = scaler.transform(engineered)

    probs = _predict_proba(model, scaled)
    scores = [score_from_prob(p) for p in probs]
    bands = [get_risk_band(score_from_prob(p)) for p in probs]
    recs = [
        "Approve" if b == "Low" else "Review" if b == "Medium" else "Decline" for b in bands
    ]

    output = df.copy()
    output["risk_score"] = scores
    output["default_probability"] = (probs * 100).round(2)
    output["risk_band"] = bands
    output["recommendation"] = recs

    return output
