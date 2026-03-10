from __future__ import annotations

from typing import Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import shap
import matplotlib.pyplot as plt


THEME = {
    "bg": "#0A0A0F",
    "text": "#E8E8F0",
    "primary": "#00FF9F",
    "danger": "#FF3B5C",
}


def shap_bar_chart(feature_names: list[str], shap_values: np.ndarray, top_n: int = 5) -> go.Figure:
    values = pd.Series(shap_values, index=feature_names)
    values_sorted = values.reindex(values.abs().sort_values(ascending=False).index)[:top_n]
    colors = [THEME["danger"] if val > 0 else THEME["primary"] for val in values_sorted.values]
    fig = go.Figure(
        data=go.Bar(
            x=values_sorted.values,
            y=values_sorted.index,
            orientation="h",
            marker=dict(color=colors),
        )
    )
    fig.update_layout(
        paper_bgcolor=THEME["bg"],
        plot_bgcolor=THEME["bg"],
        font=dict(color=THEME["text"], family="IBM Plex Mono"),
        margin=dict(l=10, r=10, t=20, b=10),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False),
    )
    fig.update_yaxes(autorange="reversed")
    return fig


def shap_waterfall_plot(explainer, data_row: np.ndarray, feature_names: list[str]):
    if callable(explainer):
        shap_values = explainer(data_row)
        shap_values.feature_names = feature_names
        shap.plots.waterfall(shap_values[0], show=False)
    else:
        values = explainer.shap_values(data_row)
        if isinstance(values, list):
            values = values[1]
        shap.plots.waterfall(shap.Explanation(values[0], feature_names=feature_names), show=False)
    return plt.gcf()


def top_positive_negative(feature_names: list[str], shap_values: np.ndarray, positive: int = 5, negative: int = 3) -> Tuple[pd.Series, pd.Series]:
    values = pd.Series(shap_values, index=feature_names)
    pos = values.sort_values(ascending=False).head(positive)
    neg = values.sort_values(ascending=True).head(negative)
    return pos, neg
