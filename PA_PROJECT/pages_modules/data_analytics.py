"""
Page 2 – Data Analytics Module
Dataset overview, distributions, correlations, route analysis.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

from utils.styles import inject_css, section_header
from utils.charts import COLORS, QUAL_PALETTE, dark_layout, pie_chart, heatmap, bar_chart
from utils.data_loader import load_preprocessed


def render():
    inject_css()
    st.markdown(section_header("🔬", "Data Analytics & Preprocessing", "MODULE 1"), unsafe_allow_html=True)

    df = load_preprocessed()
    if df is None:
        st.error("Preprocessed data not found.")
        return

    # ── Overview metrics ──────────────────────────────────────────────────────
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("📋 Total Records",   f"{len(df):,}")
    m2.metric("📊 Features",        f"{df.shape[1]}")
    m3.metric("✈️ Airlines",         f"{df['Airline'].nunique()}")
    m4.metric("🛩️ Aircraft Models",  f"{df['Model'].nunique()}")
    m5.metric("🗺️ Unique Routes",    f"{df['Route'].nunique() if 'Route' in df.columns else 'N/A'}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab1, tab2, tab4, tab5 = st.tabs([
        "📁 Dataset Overview",
        "📊 Distributions",
        "🗺️ Route Analysis",
        "⚡ Feature Stats",
    ])

    # ── TAB 1: Dataset Overview ───────────────────────────────────────────────
    with tab1:
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("#### 🗂️ Column Types")
            dtype_df = pd.DataFrame({
                "Column": df.dtypes.index,
                "Type":   df.dtypes.astype(str).values,
            })
            numeric_count    = (df.dtypes != "object").sum()
            categorical_count = (df.dtypes == "object").sum()

            type_counts = {"Numeric": int(numeric_count), "Categorical": int(categorical_count)}
            fig_types = pie_chart(list(type_counts.keys()), list(type_counts.values()),
                                  "Column Data Types", height=300)
            st.plotly_chart(fig_types, use_container_width=True)

        with col_b:
            st.markdown("#### 🕳️ Missing Values")
            missing = df.isnull().sum()
            missing = missing[missing > 0]
            if len(missing) == 0:
                st.success("✅ No missing values detected in the dataset!")
                st.info("The dataset has been completely preprocessed and cleaned.")
                # Show null pct for all columns as all-zero table
                null_df = pd.DataFrame({"Column": df.columns, "Missing": 0, "Pct (%)": 0.0})
                st.dataframe(null_df.head(10), use_container_width=True, hide_index=True)
            else:
                miss_df = pd.DataFrame({"Column": missing.index, "Missing": missing.values,
                                        "Pct (%)": (missing / len(df) * 100).round(2).values})
                st.dataframe(miss_df, use_container_width=True, hide_index=True)

        st.markdown("#### 📋 Sample Data (First 100 Rows)")
        st.dataframe(df.head(100), use_container_width=True, height=300)

        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            st.download_button("⬇️ Download Full Dataset",
                               df.to_csv(index=False).encode(),
                               "airlines_preprocessed.csv", "text/csv")

    # ── TAB 2: Distributions ──────────────────────────────────────────────────
    with tab2:
        st.markdown("#### 📊 Numeric Feature Distributions")

        num_cols = ["DelayMinutes", "FuelUsed(Liters)", "AvgCrewExperience",
                    "AvgMaintenanceCost", "FuelEfficiency", "AircraftUtilization",
                    "AvgDelayPerRoute", "Capacity"]
        num_cols = [c for c in num_cols if c in df.columns]

        selected_col = st.selectbox("Select Feature", num_cols, key="dist_col")

        d1, d2 = st.columns(2)
        with d1:
            fig_hist = go.Figure()
            fig_hist.add_trace(go.Histogram(
                x=df[selected_col].dropna(),
                nbinsx=50,
                marker=dict(
                    color=COLORS["primary"],
                    opacity=0.8,
                    line=dict(color=COLORS["secondary"], width=0.5),
                ),
                hovertemplate="Range: %{x}<br>Count: %{y}<extra></extra>",
            ))
            fig_hist.update_layout(**dark_layout(f"Distribution of {selected_col}", height=370))
            st.plotly_chart(fig_hist, use_container_width=True)

        with d2:
            # Box plot by airline
            fig_box = go.Figure()
            for i, airline in enumerate(df["Airline"].unique()):
                subset = df[df["Airline"] == airline][selected_col].dropna()
                fig_box.add_trace(go.Box(
                    y=subset, name=airline,
                    marker_color=QUAL_PALETTE[i % len(QUAL_PALETTE)],
                    boxmean=True,
                    hovertemplate=f"<b>{airline}</b><br>%{{y:.2f}}<extra></extra>",
                ))
            fig_box.update_layout(**dark_layout(f"{selected_col} by Airline", height=370))
            st.plotly_chart(fig_box, use_container_width=True)

        # Status breakdown
        st.markdown("#### 📊 Status & Airline Breakdown")
        b1, b2, b3 = st.columns(3)
        with b1:
            st.plotly_chart(pie_chart(
                df["Status"].value_counts().index.tolist(),
                df["Status"].value_counts().values.tolist(),
                "Flight Status", height=320), use_container_width=True)
        with b2:
            st.plotly_chart(pie_chart(
                df["Airline"].value_counts().index.tolist(),
                df["Airline"].value_counts().values.tolist(),
                "Airline Share", height=320), use_container_width=True)
        with b3:
            st.plotly_chart(pie_chart(
                df["Model"].value_counts().index.tolist(),
                df["Model"].value_counts().values.tolist(),
                "Aircraft Model", height=320), use_container_width=True)



    # ── TAB 4: Route Analysis ─────────────────────────────────────────────────
    with tab4:
        st.markdown("#### 🗺️ Top Routes by Avg Delay")

        if "Route" in df.columns:
            route_stats = df.groupby("Route").agg(
                AvgDelay=("DelayMinutes", "mean"),
                TotalFlights=("FlightID", "count"),
                CancelRate=("Status", lambda x: (x == "Cancelled").mean() * 100),
            ).reset_index().sort_values("AvgDelay", ascending=False)

            top_n = st.slider("Top N routes", 5, 30, 15, key="route_n")
            top_routes = route_stats.head(top_n)

            fig_route = go.Figure(go.Bar(
                x=top_routes["AvgDelay"],
                y=top_routes["Route"],
                orientation="h",
                marker=dict(
                    color=top_routes["AvgDelay"],
                    colorscale=[[0, COLORS["success"]], [0.5, COLORS["warning"]], [1, COLORS["accent"]]],
                    showscale=True,
                    colorbar=dict(
                        title=dict(text="Avg Delay (min)", font=dict(color=COLORS["muted"])),
                        thickness=12, tickfont=dict(color=COLORS["muted"]),
                    ),
                    line=dict(color="rgba(255,255,255,0.05)", width=0.5),
                ),
                hovertemplate="<b>%{y}</b><br>Avg Delay: %{x:.1f} min<extra></extra>",
            ))
            fig_route.update_layout(**dark_layout(f"Top {top_n} Routes – Average Delay", height=max(400, top_n * 28)))
            st.plotly_chart(fig_route, use_container_width=True)

            st.markdown("#### 📋 Route Statistics Table")
            st.dataframe(route_stats.round(2), use_container_width=True, height=300, hide_index=True)
        else:
            st.info("Route column not found in dataset.")

    # ── TAB 5: Feature Stats ──────────────────────────────────────────────────
    with tab5:
        st.markdown("#### 📈 Descriptive Statistics")
        numeric_df2 = df.select_dtypes(include=[np.number])
        desc = numeric_df2.describe().T.round(3)
        desc.index.name = "Feature"
        st.dataframe(desc.reset_index(), use_container_width=True, hide_index=True)


