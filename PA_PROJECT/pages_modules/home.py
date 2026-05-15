"""
Page 1 – Home Dashboard
Animated hero, KPI cards, executive summary, quick charts.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from utils.styles import inject_css, kpi_card, section_header, insight_card
from utils.charts import COLORS, QUAL_PALETTE, dark_layout, pie_chart
from utils.data_loader import load_preprocessed


def render():
    inject_css()

    df = load_preprocessed()
    if df is None:
        st.error("⚠️ Could not load preprocessed data. Check the Results folder.")
        return

    # ── Hero ──────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="hero-section">
        <div class="hero-title">✈️ Airline Operations Intelligence</div>
        <div class="hero-subtitle">
            AI-powered analytics platform delivering end-to-end operational insights —
            from delay prediction and route risk scoring to clustering, association mining,
            and neural-network performance benchmarking.
        </div>
        <div class="hero-tags">
            <span class="hero-tag">🤖 Machine Learning</span>
            <span class="hero-tag">📊 Predictive Analytics</span>
            <span class="hero-tag">🛣️ Route Intelligence</span>
            <span class="hero-tag">⚡ Real-time Insights</span>
            <span class="hero-tag">🔬 Data Science</span>
            <span class="hero-tag">🧠 ANN Modelling</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI derivations ───────────────────────────────────────────────────────
    total_flights    = len(df)
    delayed          = int((df["Status"] == "Delayed").sum())
    cancelled        = int((df["Status"] == "Cancelled").sum())
    on_time          = int((df["Status"] == "OnTime").sum())
    num_aircraft     = df["AircraftID"].nunique()
    num_routes       = df["Route"].nunique() if "Route" in df.columns else 0
    avg_delay        = round(df["DelayMinutes"].mean(), 1)
    avg_fuel         = round(df["FuelUsed(Liters)"].mean(), 0)
    delay_rate_pct   = round(delayed   / total_flights * 100, 1)
    cancel_rate_pct  = round(cancelled / total_flights * 100, 1)
    on_time_rate_pct = round(on_time   / total_flights * 100, 1)

    # ── Row 1 KPIs ────────────────────────────────────────────────────────────
    st.markdown(section_header("📊", "Executive KPI Overview", "LIVE"), unsafe_allow_html=True)
    cols = st.columns(4)
    cards = [
        ("✈️", f"{total_flights:,}",  "Total Flights",     "",                      True,  "primary"),
        ("⏱️", f"{delayed:,}",        "Delayed Flights",   f"{delay_rate_pct}% of total",   False, "warning"),
        ("❌", f"{cancelled:,}",       "Cancelled Flights", f"{cancel_rate_pct}% of total",  False, "accent"),
        ("✅", f"{on_time:,}",         "On-Time Flights",   f"{on_time_rate_pct}% of total", True,  "success"),
    ]
    for col, (icon, val, lbl, delta, up, variant) in zip(cols, cards):
        with col:
            st.markdown(kpi_card(icon, val, lbl, delta, up, variant), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Row 2 KPIs ────────────────────────────────────────────────────────────
    cols2 = st.columns(4)
    cards2 = [
        ("🛩️", f"{num_aircraft:,}",  "Unique Aircraft",  "",                   True,  "info"),
        ("🗺️", f"{num_routes:,}",    "Unique Routes",    "",                   True,  "primary"),
        ("⏰", f"{avg_delay} min",    "Avg Delay",        "across all flights", False, "warning"),
        ("⛽", f"{int(avg_fuel):,} L","Avg Fuel Used",    "per flight",         True,  "info"),
    ]
    for col, (icon, val, lbl, delta, up, variant) in zip(cols2, cards2):
        with col:
            st.markdown(kpi_card(icon, val, lbl, delta, up, variant), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts Row ────────────────────────────────────────────────────────────
    st.markdown(section_header("📈", "Operational Overview"), unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1.2, 1.2, 1.6])

    with c1:
        status_counts = df["Status"].value_counts()
        st.plotly_chart(pie_chart(status_counts.index.tolist(),
                                  status_counts.values.tolist(),
                                  "Flight Status Distribution", height=360),
                        use_container_width=True)

    with c2:
        airline_counts = df["Airline"].value_counts()
        st.plotly_chart(pie_chart(airline_counts.index.tolist(),
                                  airline_counts.values.tolist(),
                                  "Flights by Airline", height=360),
                        use_container_width=True)

    with c3:
        monthly = df.groupby("FlightMonth").size().reset_index(name="Flights")
        month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        monthly["MonthName"] = monthly["FlightMonth"].apply(lambda x: month_names[x-1])
        fig_monthly = go.Figure(go.Bar(
            x=monthly["MonthName"], y=monthly["Flights"],
            marker=dict(
                color=monthly["Flights"],
                colorscale=[[0, COLORS["surface"]], [1, COLORS["primary"]]],
                showscale=False,
                line=dict(color="rgba(255,255,255,0.05)", width=0.5),
            ),
            hovertemplate="<b>%{x}</b><br>Flights: %{y:,}<extra></extra>",
        ))
        fig_monthly.update_layout(**dark_layout("Monthly Flight Volume", height=360))
        st.plotly_chart(fig_monthly, use_container_width=True)

    # ── Second chart row ──────────────────────────────────────────────────────
    c4, c5 = st.columns(2)
    with c4:
        model_delay = df.groupby("Model")["DelayMinutes"].mean().reset_index()
        model_delay.columns = ["Model", "AvgDelay"]
        model_delay = model_delay.sort_values("AvgDelay", ascending=False)
        fig_model = go.Figure(go.Bar(
            x=model_delay["Model"], y=model_delay["AvgDelay"],
            marker=dict(color=QUAL_PALETTE[:len(model_delay)],
                        line=dict(color="rgba(255,255,255,0.05)", width=0.5)),
            hovertemplate="<b>%{x}</b><br>Avg Delay: %{y:.1f} min<extra></extra>",
        ))
        fig_model.update_layout(**dark_layout("Avg Delay by Aircraft Model", height=360))
        st.plotly_chart(fig_model, use_container_width=True)

    with c5:
        day_names = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
        dow_delay = df.groupby("FlightDayOfWeek")["DelayMinutes"].mean().reset_index()
        dow_delay["Day"] = dow_delay["FlightDayOfWeek"].apply(lambda x: day_names[x])
        fig_dow = go.Figure(go.Bar(
            x=dow_delay["Day"], y=dow_delay["DelayMinutes"],
            marker=dict(
                color=dow_delay["DelayMinutes"],
                colorscale=[[0, COLORS["success"]], [0.5, COLORS["warning"]], [1, COLORS["accent"]]],
                showscale=True,
                colorbar=dict(
                    title=dict(text="Min", font=dict(color=COLORS["muted"])),
                    thickness=10, len=0.6,
                    tickfont=dict(color=COLORS["muted"]),
                ),
            ),
            hovertemplate="<b>%{x}</b><br>Avg Delay: %{y:.1f} min<extra></extra>",
        ))
        fig_dow.update_layout(**dark_layout("Avg Delay by Day of Week", height=360))
        st.plotly_chart(fig_dow, use_container_width=True)

    # ── Insights ──────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(section_header("💡", "Quick Insights", "AI GENERATED"), unsafe_allow_html=True)
    worst_airline = df.groupby("Airline")["DelayMinutes"].mean().idxmax()
    best_model    = df.groupby("Model")["DelayMinutes"].mean().idxmin()
    peak_month    = month_names[df.groupby("FlightMonth").size().idxmax() - 1]
    worst_dow     = day_names[df.groupby("FlightDayOfWeek")["DelayMinutes"].mean().idxmax()]

    ic1, ic2, ic3 = st.columns(3)
    with ic1:
        st.markdown(insight_card("🚨 Highest Cancellation Rate",
            f"{cancel_rate_pct}% of all {total_flights:,} flights were cancelled — "
            "a key area for operational improvement and schedule reliability."), unsafe_allow_html=True)
        st.markdown(insight_card("📅 Peak Traffic Month",
            f"{peak_month} recorded the highest flight volume across all routes and airlines, "
            "indicating seasonal demand surge."), unsafe_allow_html=True)
    with ic2:
        st.markdown(insight_card("✈️ Best Performing Aircraft",
            f"{best_model} aircraft recorded the lowest average delay, "
            "suggesting superior operational efficiency and reliability."), unsafe_allow_html=True)
        st.markdown(insight_card("📆 Worst Delay Day",
            f"Flights on {worst_dow}s consistently show the highest average delays — "
            "consider scheduling optimisation for this weekday."), unsafe_allow_html=True)
    with ic3:
        st.markdown(insight_card("🏢 Airline Delay Leader",
            f"{worst_airline} records the highest average delay time among all carriers — "
            "targeted delay reduction strategies are recommended."), unsafe_allow_html=True)
        st.markdown(insight_card("⛽ Fuel Intelligence",
            f"Average fuel consumption of {int(avg_fuel):,} litres/flight with high variance, "
            "indicating significant optimisation potential across routes."), unsafe_allow_html=True)

    # ── Data coverage ─────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(section_header("📁", "Data Coverage"), unsafe_allow_html=True)
    prog_cols = st.columns(4)
    coverages = [
        ("Airlines",       len(df["Airline"].unique()),       4),
        ("Aircraft Models",len(df["Model"].unique()),         4),
        ("Routes",         num_routes,                       150),
        ("Months",         df["FlightMonth"].nunique(),       12),
    ]
    for col, (lbl, val, total) in zip(prog_cols, coverages):
        with col:
            pct = min(val / total, 1.0)
            st.markdown(f"**{lbl}** — {val}")
            st.progress(pct)
