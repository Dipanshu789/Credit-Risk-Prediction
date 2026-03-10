from __future__ import annotations

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


THEME = {
    "bg": "#0A0A0F",
    "surface": "#111118",
    "text": "#E8E8F0",
    "muted": "#4A4A6A",
    "primary": "#00FF9F",
    "warning": "#FFB627",
    "danger": "#FF3B5C",
    "accent": "#2A2A4A",
}


def pie_risk_distribution(df: pd.DataFrame) -> go.Figure:
    counts = df["risk_band"].value_counts().reindex(["Low", "Medium", "High"]).fillna(0)
    colors = [THEME["primary"], THEME["warning"], THEME["danger"]]
    fig = go.Figure(
        data=[go.Pie(labels=counts.index, values=counts.values, marker=dict(colors=colors, line=dict(color=THEME["bg"], width=1)))]
    )
    fig.update_layout(
        paper_bgcolor=THEME["bg"],
        plot_bgcolor=THEME["bg"],
        font=dict(color=THEME["text"], family="IBM Plex Mono"),
        legend=dict(orientation="h", y=-0.1),
        margin=dict(l=10, r=10, t=30, b=10),
    )
    return fig


def score_histogram(df: pd.DataFrame) -> go.Figure:
    fig = px.histogram(df, x="risk_score", nbins=20, color_discrete_sequence=[THEME["accent"]])
    fig.update_layout(
        paper_bgcolor=THEME["bg"],
        plot_bgcolor=THEME["bg"],
        font=dict(color=THEME["text"], family="IBM Plex Mono"),
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis=dict(title="Risk Score", showgrid=False),
        yaxis=dict(title="Count", showgrid=False),
    )
    fig.add_vrect(x0=0, x1=400, fillcolor=THEME["primary"], opacity=0.08, line_width=0)
    fig.add_vrect(x0=400, x1=700, fillcolor=THEME["warning"], opacity=0.08, line_width=0)
    fig.add_vrect(x0=700, x1=1000, fillcolor=THEME["danger"], opacity=0.08, line_width=0)
    return fig


def roc_curve_plot(fpr: list[float], tpr: list[float]) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=fpr, y=tpr, mode="lines", line=dict(color=THEME["primary"], width=2), name="ROC"))
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color=THEME["muted"], dash="dash"), name="Random"))
    fig.update_layout(
        paper_bgcolor=THEME["bg"],
        plot_bgcolor=THEME["bg"],
        font=dict(color=THEME["text"], family="IBM Plex Mono"),
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis=dict(title="False Positive Rate", showgrid=False),
        yaxis=dict(title="True Positive Rate", showgrid=False),
    )
    return fig


def confusion_heatmap(matrix: list[list[int]]) -> go.Figure:
    fig = go.Figure(
        data=go.Heatmap(
            z=matrix,
            x=["Pred 0", "Pred 1"],
            y=["Actual 0", "Actual 1"],
            colorscale=[[0, THEME["bg"]], [1, THEME["danger"]]],
        )
    )
    fig.update_layout(
        paper_bgcolor=THEME["bg"],
        plot_bgcolor=THEME["bg"],
        font=dict(color=THEME["text"], family="IBM Plex Mono"),
        margin=dict(l=10, r=10, t=30, b=10),
    )
    return fig


def feature_importance_bar(features: list[str], values: list[float]) -> go.Figure:
    fig = go.Figure(
        data=go.Bar(
            x=values,
            y=features,
            orientation="h",
            marker=dict(color=THEME["primary"]),
        )
    )
    fig.update_layout(
        paper_bgcolor=THEME["bg"],
        plot_bgcolor=THEME["bg"],
        font=dict(color=THEME["text"], family="IBM Plex Mono"),
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False),
    )
    fig.update_yaxes(autorange="reversed")
    return fig
