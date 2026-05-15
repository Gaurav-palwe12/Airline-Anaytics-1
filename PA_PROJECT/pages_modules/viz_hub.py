"""
Page 8 – Visualisation Hub
Dedicated interactive visual analytics section.
Heatmaps, trend lines, cluster scatter, delay patterns, fuel trends.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

from utils.styles import inject_css, section_header
from utils.charts import COLORS, QUAL_PALETTE, dark_layout
from utils.data_loader import load_preprocessed, load_clustering


def render():
    inject_css()
    st.markdown(section_header("🎨", "Visualisation Hub", "MODULE 7"), unsafe_allow_html=True)

    df  = load_preprocessed()
    cdf = load_clustering()

    if df is None:
        st.error("Preprocessed data not found.")
        return

    month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    day_names   = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]

    tab4, tab5 = st.tabs([
        "⏱️ Delay Patterns",
        "🌍 Operational Maps",
    ])



    # ── TAB 4: Delay Patterns ─────────────────────────────────────────────────
    with tab4:
        st.markdown("#### ⏱️ Delay Distribution Analysis")
        fig_hist_all = go.Figure()
        for i, airline in enumerate(df["Airline"].unique()):
            sub = df[df["Airline"] == airline]["DelayMinutes"]
            fig_hist_all.add_trace(go.Histogram(
                x=sub, name=airline, nbinsx=40, opacity=0.65,
                marker=dict(color=QUAL_PALETTE[i % len(QUAL_PALETTE)]),
                hovertemplate=f"<b>{airline}</b><br>Delay: %{{x:.0f}} min<br>Count: %{{y}}<extra></extra>",
            ))
        fig_hist_all.update_layout(**dark_layout("Delay Minute Distribution by Airline", height=400),
                                   barmode="overlay")
        st.plotly_chart(fig_hist_all, use_container_width=True)

        # Delay buckets
        st.markdown("#### 📊 Delay Bucket Analysis")
        bins   = [0, 15, 30, 60, 90, 121]
        labels = ["0-15 min", "16-30 min", "31-60 min", "61-90 min", "90+ min"]
        df["DelayBucket"] = pd.cut(df["DelayMinutes"], bins=bins, labels=labels, right=True)
        bucket_counts = df["DelayBucket"].value_counts().sort_index()

        fig_bucket = go.Figure(go.Bar(
            x=bucket_counts.index.astype(str), y=bucket_counts.values,
            marker=dict(
                color=[COLORS["success"], COLORS["success"], COLORS["warning"],
                       COLORS["accent"], "#FF1744"],
                line=dict(color="rgba(255,255,255,0.05)", width=0.5),
            ),
            hovertemplate="<b>%{x}</b><br>Flights: %{y:,}<extra></extra>",
        ))
        fig_bucket.update_layout(**dark_layout("Flight Count by Delay Bucket", height=360))
        st.plotly_chart(fig_bucket, use_container_width=True)

    # ── TAB 5: Operational Maps ────────────────────────────────────────────────
    with tab5:
        st.markdown("#### 🌍 Country-level Flight Volume")
        country_data = df["SourceCountry"].value_counts().head(20).reset_index()
        country_data.columns = ["Country", "Flights"]

        fig_country = go.Figure(go.Bar(
            x=country_data["Flights"], y=country_data["Country"],
            orientation="h",
            marker=dict(
                color=country_data["Flights"],
                colorscale=[[0, COLORS["surface"]], [1, COLORS["secondary"]]],
                showscale=False,
                line=dict(color="rgba(255,255,255,0.05)", width=0.5),
            ),
            hovertemplate="<b>%{y}</b><br>Departures: %{x:,}<extra></extra>",
        ))
        fig_country.update_layout(**dark_layout("Top 20 Source Countries by Departures", height=560))
        st.plotly_chart(fig_country, use_container_width=True)

        # Airline × status sunburst
        st.markdown("#### ☀️ Airline × Status Sunburst")
        sun_data = df.groupby(["Airline", "Status"]).size().reset_index(name="Count")
        fig_sun = go.Figure(go.Sunburst(
            ids=sun_data["Airline"] + " / " + sun_data["Status"],
            labels=sun_data["Airline"] + " / " + sun_data["Status"],
            parents=sun_data["Airline"],
            values=sun_data["Count"],
            branchvalues="total",
            marker=dict(colors=QUAL_PALETTE * 3, line=dict(color="#0F0F1A", width=2)),
            hovertemplate="<b>%{label}</b><br>Flights: %{value:,}<extra></extra>",
            textfont=dict(color="white"),
        ))
        fig_sun.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            title=dict(text="Airline × Flight Status Sunburst",
                       font=dict(color=COLORS["text"], size=14)),
            height=520, margin=dict(l=20, r=20, t=60, b=20),
        )
        st.plotly_chart(fig_sun, use_container_width=True)
