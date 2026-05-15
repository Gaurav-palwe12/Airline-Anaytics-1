"""
Shared chart helpers – colour palette, layout defaults, reusable Plotly builders.
Compatible with Plotly 6.x
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

# ─── Brand Palette ────────────────────────────────────────────────────────────
COLORS = {
    "primary":   "#6C63FF",
    "secondary": "#00D4FF",
    "accent":    "#FF6B6B",
    "success":   "#00E396",
    "warning":   "#FEB019",
    "info":      "#775DD0",
    "bg_dark":   "#0F0F1A",
    "bg_card":   "#1A1A2E",
    "surface":   "#16213E",
    "text":      "#E2E8F0",
    "muted":     "#94A3B8",
}

SEQ_PALETTE  = px.colors.sequential.Plasma
QUAL_PALETTE = [
    "#6C63FF", "#00D4FF", "#FF6B6B", "#00E396",
    "#FEB019", "#FF66C3", "#775DD0", "#46B3E6",
]

# ── Helper: colorbar dict compatible with Plotly 6.x ──────────────────────────
def _colorbar(title_text: str, thickness: int = 12) -> dict:
    return dict(
        title=dict(text=title_text, font=dict(color=COLORS["muted"])),
        thickness=thickness,
        tickfont=dict(color=COLORS["muted"]),
    )


def dark_layout(title: str = "", height: int = 420, **kwargs) -> dict:
    base = dict(
        title=dict(text=title, font=dict(color=COLORS["text"], size=16, family="Inter, sans-serif")),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=COLORS["muted"], family="Inter, sans-serif", size=12),
        height=height,
        margin=dict(l=40, r=20, t=50, b=40),
        legend=dict(
            bgcolor="rgba(255,255,255,0.05)",
            bordercolor="rgba(255,255,255,0.1)",
            borderwidth=1,
            font=dict(color=COLORS["text"]),
        ),
        xaxis=dict(
            gridcolor="rgba(255,255,255,0.05)",
            zerolinecolor="rgba(255,255,255,0.1)",
            color=COLORS["muted"],
        ),
        yaxis=dict(
            gridcolor="rgba(255,255,255,0.05)",
            zerolinecolor="rgba(255,255,255,0.1)",
            color=COLORS["muted"],
        ),
    )
    base.update(kwargs)
    return base


# ─── Reusable Builders ────────────────────────────────────────────────────────

def bar_chart(df: pd.DataFrame, x: str, y: str, title: str = "",
              color: str = None, horizontal: bool = False,
              height: int = 400) -> go.Figure:
    c = color or COLORS["primary"]
    if horizontal:
        fig = go.Figure(go.Bar(
            x=df[y], y=df[x], orientation="h",
            marker=dict(
                color=df[y],
                colorscale=[[0, COLORS["surface"]], [1, c]],
                showscale=False,
                line=dict(color="rgba(255,255,255,0.05)", width=0.5),
            ),
            hovertemplate=f"<b>%{{y}}</b><br>{y}: %{{x:,.2f}}<extra></extra>",
        ))
    else:
        fig = go.Figure(go.Bar(
            x=df[x], y=df[y],
            marker=dict(
                color=df[y],
                colorscale=[[0, COLORS["surface"]], [1, c]],
                showscale=False,
                line=dict(color="rgba(255,255,255,0.05)", width=0.5),
            ),
            hovertemplate=f"<b>%{{x}}</b><br>{y}: %{{y:,.2f}}<extra></extra>",
        ))
    fig.update_layout(**dark_layout(title=title, height=height))
    return fig


def pie_chart(labels, values, title: str = "", height: int = 380) -> go.Figure:
    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(
            colors=QUAL_PALETTE[:len(labels)],
            line=dict(color=COLORS["bg_dark"], width=2),
        ),
        textinfo="percent+label",
        textfont=dict(color=COLORS["text"], size=12),
        hovertemplate="<b>%{label}</b><br>Count: %{value:,}<br>Share: %{percent}<extra></extra>",
    ))
    fig.update_layout(**dark_layout(title=title, height=height))
    return fig


def line_chart(x, y, title: str = "", name: str = "", color: str = None,
               height: int = 380) -> go.Figure:
    c = color or COLORS["primary"]
    r, g, b = int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)
    fig = go.Figure(go.Scatter(
        x=x, y=y, mode="lines+markers", name=name,
        line=dict(color=c, width=2.5),
        marker=dict(color=c, size=6),
        fill="tozeroy",
        fillcolor=f"rgba({r},{g},{b},0.08)",
        hovertemplate="%{y:,.2f}<extra></extra>",
    ))
    fig.update_layout(**dark_layout(title=title, height=height))
    return fig


def heatmap(z, x, y, title: str = "", height: int = 450) -> go.Figure:
    fig = go.Figure(go.Heatmap(
        z=z, x=x, y=y,
        colorscale="Viridis",
        hovertemplate="x: %{x}<br>y: %{y}<br>value: %{z:.3f}<extra></extra>",
    ))
    fig.update_layout(**dark_layout(title=title, height=height))
    return fig


def scatter_3d(df: pd.DataFrame, x: str, y: str, z: str,
               color_col: str = None, title: str = "",
               height: int = 500) -> go.Figure:
    if color_col:
        colors_raw = df[color_col].astype(str)
        unique = sorted(colors_raw.unique())
        color_map = {v: QUAL_PALETTE[i % len(QUAL_PALETTE)] for i, v in enumerate(unique)}
        marker_colors = [color_map[c] for c in colors_raw]
    else:
        marker_colors = COLORS["primary"]

    fig = go.Figure(go.Scatter3d(
        x=df[x], y=df[y], z=df[z],
        mode="markers",
        marker=dict(
            size=4,
            color=marker_colors,
            opacity=0.75,
            line=dict(width=0),
        ),
        hovertemplate=f"{x}: %{{x:.2f}}<br>{y}: %{{y:.2f}}<br>{z}: %{{z:.2f}}<extra></extra>",
    ))
    fig.update_layout(
        title=dict(text=title, font=dict(color=COLORS["text"], size=15)),
        paper_bgcolor="rgba(0,0,0,0)",
        height=height,
        scene=dict(
            xaxis=dict(title=x, backgroundcolor="rgba(0,0,0,0)",
                       gridcolor="rgba(255,255,255,0.1)", color=COLORS["muted"]),
            yaxis=dict(title=y, backgroundcolor="rgba(0,0,0,0)",
                       gridcolor="rgba(255,255,255,0.1)", color=COLORS["muted"]),
            zaxis=dict(title=z, backgroundcolor="rgba(0,0,0,0)",
                       gridcolor="rgba(255,255,255,0.1)", color=COLORS["muted"]),
        ),
        margin=dict(l=0, r=0, t=50, b=0),
    )
    return fig
