"""
Page 7 – Advanced Business Analytics
High-risk routes, inefficient aircraft, airport bottlenecks,
delay trends, fuel efficiency, operational intelligence.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from utils.styles import inject_css, section_header, insight_card
from utils.charts import COLORS, QUAL_PALETTE, dark_layout, bar_chart
from utils.data_loader import load_preprocessed


def render():
    inject_css()
    st.markdown(section_header("📡", "Advanced Business Analytics", "MODULE 6"),
                unsafe_allow_html=True)

    df = load_preprocessed()
    if df is None:
        st.error("Preprocessed data not found.")
        return

    tab1, tab2, tab3, tab5 = st.tabs([
        "🚨 High-Risk Routes",
        "✈️ Aircraft Analysis",
        "🏢 Airport Bottlenecks",
        "⛽ Fuel Analytics",
    ])

    # ── TAB 1: High-Risk Routes ────────────────────────────────────────────────
    with tab1:
        st.markdown("#### 🚨 Route Risk Scoring")

        route_stats = df.groupby("Route").agg(
            AvgDelay       =("DelayMinutes", "mean"),
            TotalFlights   =("FlightID",     "count"),
            CancelRate     =("Status",       lambda x: (x == "Cancelled").mean() * 100),
            DelayRate      =("IsDelayed",    "mean"),
            AvgFuel        =("FuelUsed(Liters)", "mean"),
        ).reset_index()

        # Composite risk score (weighted)
        route_stats["RiskScore"] = (
            route_stats["AvgDelay"]   / route_stats["AvgDelay"].max()   * 0.35 +
            route_stats["CancelRate"] / 100                             * 0.40 +
            route_stats["DelayRate"]                                    * 0.25
        ).round(4)

        top_n = st.slider("Top N High-Risk Routes", 5, 30, 15, key="hr_n")
        top_risk = route_stats.sort_values("RiskScore", ascending=False).head(top_n)

        fig_risk = go.Figure(go.Bar(
            x=top_risk["RiskScore"],
            y=top_risk["Route"],
            orientation="h",
            marker=dict(
                color=top_risk["RiskScore"],
                colorscale=[[0, COLORS["warning"]], [1, COLORS["accent"]]],
                showscale=True,
                colorbar=dict(
                    title=dict(text="Risk", font=dict(color=COLORS["muted"])),
                    thickness=12, tickfont=dict(color=COLORS["muted"]),
                ),
                line=dict(color="rgba(255,255,255,0.05)", width=0.5),
            ),
            hovertemplate="<b>%{y}</b><br>Risk Score: %{x:.4f}<extra></extra>",
        ))
        fig_risk.update_layout(**dark_layout(f"Top {top_n} High-Risk Routes", height=max(400, top_n * 28)))
        st.plotly_chart(fig_risk, use_container_width=True)

        # Risk table
        display_cols = ["Route", "RiskScore", "AvgDelay", "CancelRate", "DelayRate", "TotalFlights"]
        st.dataframe(top_risk[display_cols].round(3).reset_index(drop=True),
                     use_container_width=True, hide_index=True)
        st.download_button("⬇️ Export Route Risk Report",
                           route_stats.sort_values("RiskScore", ascending=False).to_csv(index=False).encode(),
                           "route_risk_report.csv", "text/csv")

    # ── TAB 2: Aircraft Analysis ───────────────────────────────────────────────
    with tab2:
        st.markdown("#### ✈️ Inefficiency Analysis by Aircraft")

        aircraft_stats = df.groupby(["Model", "Airline"]).agg(
            AvgDelay       =("DelayMinutes",    "mean"),
            AvgFuel        =("FuelUsed(Liters)", "mean"),
            AvgMaint       =("AvgMaintenanceCost", "mean"),
            AvgEfficiency  =("FuelEfficiency",    "mean"),
            TotalFlights   =("FlightID",          "count"),
            CancelRate     =("Status", lambda x: (x == "Cancelled").mean() * 100),
        ).reset_index().round(2)

        a1, a2 = st.columns(2)
        with a1:
            fig_maint = go.Figure()
            for i, model in enumerate(df["Model"].unique()):
                sub = aircraft_stats[aircraft_stats["Model"] == model]
                fig_maint.add_trace(go.Bar(
                    x=sub["Airline"], y=sub["AvgMaint"], name=model,
                    marker=dict(color=QUAL_PALETTE[i % len(QUAL_PALETTE)],
                                line=dict(color="rgba(255,255,255,0.05)", width=0.5)),
                    hovertemplate=f"<b>{model}</b> – %{{x}}<br>Avg Maint: $%{{y:,.0f}}<extra></extra>",
                ))
            fig_maint.update_layout(**dark_layout("Avg Maintenance Cost by Model & Airline", height=380),
                                    barmode="group")
            st.plotly_chart(fig_maint, use_container_width=True)

        with a2:
            fig_delay_model = go.Figure()
            for i, model in enumerate(df["Model"].unique()):
                sub = aircraft_stats[aircraft_stats["Model"] == model]
                fig_delay_model.add_trace(go.Bar(
                    x=sub["Airline"], y=sub["AvgDelay"], name=model,
                    marker=dict(color=QUAL_PALETTE[i % len(QUAL_PALETTE)],
                                line=dict(color="rgba(255,255,255,0.05)", width=0.5)),
                    hovertemplate=f"<b>{model}</b> – %{{x}}<br>Avg Delay: %{{y:.1f}} min<extra></extra>",
                ))
            fig_delay_model.update_layout(**dark_layout("Avg Delay by Model & Airline", height=380),
                                          barmode="group")
            st.plotly_chart(fig_delay_model, use_container_width=True)



    # ── TAB 3: Airport Bottlenecks ─────────────────────────────────────────────
    with tab3:
        st.markdown("#### 🏢 Busiest Source Airports")
        src_counts = df["SourceAirportName"].value_counts().head(20).reset_index()
        src_counts.columns = ["Airport", "Flights"]

        fig_src = go.Figure(go.Bar(
            x=src_counts["Flights"], y=src_counts["Airport"],
            orientation="h",
            marker=dict(
                color=src_counts["Flights"],
                colorscale=[[0, COLORS["surface"]], [1, COLORS["secondary"]]],
                showscale=False,
                line=dict(color="rgba(255,255,255,0.05)", width=0.5),
            ),
            hovertemplate="<b>%{y}</b><br>Departures: %{x:,}<extra></extra>",
        ))
        fig_src.update_layout(**dark_layout("Top 20 Source Airports by Departures", height=540))
        st.plotly_chart(fig_src, use_container_width=True)

        st.markdown("#### 🏢 Busiest Destination Airports")
        dst_counts = df["DestAirportName"].value_counts().head(20).reset_index()
        dst_counts.columns = ["Airport", "Flights"]
        fig_dst = go.Figure(go.Bar(
            x=dst_counts["Flights"], y=dst_counts["Airport"],
            orientation="h",
            marker=dict(
                color=dst_counts["Flights"],
                colorscale=[[0, COLORS["surface"]], [1, COLORS["primary"]]],
                showscale=False,
                line=dict(color="rgba(255,255,255,0.05)", width=0.5),
            ),
            hovertemplate="<b>%{y}</b><br>Arrivals: %{x:,}<extra></extra>",
        ))
        fig_dst.update_layout(**dark_layout("Top 20 Destination Airports by Arrivals", height=540))
        st.plotly_chart(fig_dst, use_container_width=True)



    # ── TAB 5: Fuel Analytics ─────────────────────────────────────────────────
    with tab5:
        st.markdown("#### ⛽ Fuel Consumption Analysis")

        f1, f2 = st.columns(2)
        with f1:
            # Fuel by model
            fuel_model = df.groupby("Model")["FuelUsed(Liters)"].mean().reset_index()
            fuel_model.columns = ["Model", "AvgFuel"]
            fig_fm = go.Figure(go.Bar(
                x=fuel_model["Model"], y=fuel_model["AvgFuel"],
                marker=dict(
                    color=QUAL_PALETTE[:len(fuel_model)],
                    line=dict(color="rgba(255,255,255,0.05)", width=0.5),
                ),
                hovertemplate="<b>%{x}</b><br>Avg Fuel: %{y:,.0f} L<extra></extra>",
            ))
            fig_fm.update_layout(**dark_layout("Avg Fuel Use by Aircraft Model", height=360))
            st.plotly_chart(fig_fm, use_container_width=True)

        with f2:
            # Fuel efficiency distribution
            fig_eff = go.Figure()
            for i, airline in enumerate(df["Airline"].unique()):
                sub = df[df["Airline"] == airline]["FuelEfficiency"].dropna()
                fig_eff.add_trace(go.Box(
                    y=sub, name=airline,
                    marker_color=QUAL_PALETTE[i % len(QUAL_PALETTE)],
                    boxmean=True,
                    hovertemplate=f"<b>{airline}</b><br>Eff: %{{y:.2f}}<extra></extra>",
                ))
            fig_eff.update_layout(**dark_layout("Fuel Efficiency Distribution by Airline", height=360))
            st.plotly_chart(fig_eff, use_container_width=True)

        # Monthly fuel trend
        month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        monthly_fuel = df.groupby("FlightMonth")["FuelUsed(Liters)"].mean().reset_index()
        monthly_fuel["Month"] = monthly_fuel["FlightMonth"].apply(lambda x: month_names[x-1])
        fig_mf = go.Figure(go.Scatter(
            x=monthly_fuel["Month"], y=monthly_fuel["FuelUsed(Liters)"],
            mode="lines+markers",
            line=dict(color=COLORS["warning"], width=2.5),
            marker=dict(size=8, color=COLORS["warning"]),
            fill="tozeroy", fillcolor="rgba(254,176,25,0.08)",
            hovertemplate="%{x}<br>Avg Fuel: %{y:,.0f} L<extra></extra>",
        ))
        fig_mf.update_layout(**dark_layout("Monthly Average Fuel Consumption", height=360))
        st.plotly_chart(fig_mf, use_container_width=True)

        # Insights
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(section_header("💡", "Business Intelligence"), unsafe_allow_html=True)
        most_fuel_model = df.groupby("Model")["FuelUsed(Liters)"].mean().idxmax()
        best_eff_airline = df.groupby("Airline")["FuelEfficiency"].mean().idxmax()
        ic1, ic2, ic3 = st.columns(3)
        with ic1:
            st.markdown(insight_card(
                "⛽ Highest Fuel Consumer",
                f"{most_fuel_model} aircraft consumes the most fuel on average. "
                "Route optimisation and load factor improvements can reduce costs by 10-15%."),
                unsafe_allow_html=True)
        with ic2:
            st.markdown(insight_card(
                "🌿 Best Fuel Efficiency",
                f"{best_eff_airline} leads in fuel efficiency metrics. "
                "Their fleet management and routing practices should be benchmarked."),
                unsafe_allow_html=True)
        with ic3:
            risk_route = df.groupby("Route")["DelayMinutes"].mean().idxmax()
            st.markdown(insight_card(
                "🚨 Highest Delay Route",
                f"Route with highest avg delay needs urgent schedule review, "
                "crew allocation assessment, and potential slot renegotiation."),
                unsafe_allow_html=True)
