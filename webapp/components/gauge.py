from __future__ import annotations

import plotly.graph_objects as go


THEME = {
    "bg": "#0A0A0F",
    "text": "#E8E8F0",
    "primary": "#00FF9F",
    "warning": "#FFB627",
    "danger": "#FF3B5C",
}


def build_risk_gauge(score: int) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number=dict(font=dict(color=THEME["text"], size=36, family="IBM Plex Mono")),
            gauge={
                "axis": {"range": [0, 1000], "tickwidth": 1, "tickcolor": THEME["text"]},
                "bar": {"color": "rgba(255,255,255,0.15)"},
                "bgcolor": THEME["bg"],
                "borderwidth": 1,
                "bordercolor": "rgba(255,255,255,0.12)",
                "steps": [
                    {"range": [0, 400], "color": THEME["danger"]},
                    {"range": [400, 700], "color": THEME["warning"]},
                    {"range": [700, 1000], "color": THEME["primary"]},
                ],
                "threshold": {
                    "line": {"color": THEME["text"], "width": 2},
                    "thickness": 0.75,
                    "value": score,
                },
            },
            title={"text": "RISK SCORE", "font": {"color": THEME["text"], "family": "Space Mono"}},
        )
    )
    fig.update_layout(
        paper_bgcolor=THEME["bg"],
        plot_bgcolor=THEME["bg"],
        margin=dict(l=10, r=10, t=40, b=10),
    )
    return fig
