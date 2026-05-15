"""
Page 3 – Association Rule Mining
Apriori / FP-Growth output, support–confidence–lift charts, rule explorer.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

from utils.styles import inject_css, section_header, insight_card
from utils.charts import COLORS, QUAL_PALETTE, dark_layout
from utils.data_loader import load_association_rules


# ── Explanation texts ──────────────────────────────────────────────────────────
EXPLANATIONS = {
    "Support":    ("Support measures how frequently an itemset appears in all transactions.\n"
                   "Formula: Support(A→B) = P(A ∩ B)\n"
                   "Higher support = more frequent pattern. Typically threshold is set at 0.1–0.3."),
    "Confidence": ("Confidence measures how often a rule is correct given the antecedent appears.\n"
                   "Formula: Confidence(A→B) = P(A ∩ B) / P(A)\n"
                   "High confidence = strong directional relationship. Threshold usually 0.5+."),
    "Lift":       ("Lift measures the strength of association compared to random chance.\n"
                   "Formula: Lift(A→B) = Confidence(A→B) / P(B)\n"
                   "Lift > 1 = positive association, = 1 means independent, < 1 = negative."),
    "Apriori":    ("Apriori is a classic algorithm for frequent itemset mining.\n"
                   "It iteratively builds itemsets by pruning combinations below the minimum support.\n"
                   "Advantage: easy to understand. Disadvantage: slow on large datasets."),
    "FP-Growth":  ("FP-Growth (Frequent Pattern Growth) mines patterns using an FP-Tree structure.\n"
                   "It avoids repeated database scans, making it significantly faster than Apriori.\n"
                   "Ideal for large transaction datasets like airline operations logs."),
}


def render():
    inject_css()
    st.markdown(section_header("🔗", "Association Rule Mining", "MODULE 2"), unsafe_allow_html=True)

    df = load_association_rules()
    if df is None or df.empty:
        st.error("Association rules file not found or empty.")
        return

    # ── Overview metrics ──────────────────────────────────────────────────────
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📏 Total Rules",       f"{len(df)}")
    m2.metric("📊 Avg Support",       f"{df['support'].mean():.4f}")
    m3.metric("🎯 Avg Confidence",    f"{df['confidence'].mean():.4f}")
    m4.metric("⚡ Avg Lift",          f"{df['lift'].mean():.4f}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Rule Table ────────────────────────────────────────────────────────────
    st.markdown(section_header("📋", "Discovered Rules"), unsafe_allow_html=True)

    # Filters
    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        min_sup = st.slider("Min Support",    0.0, 1.0, float(df["support"].min()), 0.001, key="arm_sup")
    with fc2:
        min_conf = st.slider("Min Confidence", 0.0, 1.0, float(df["confidence"].min()), 0.001, key="arm_conf")
    with fc3:
        min_lift = st.slider("Min Lift",      0.0, float(df["lift"].max()) + 0.1,
                             float(df["lift"].min()), 0.01, key="arm_lift")

    filtered = df[
        (df["support"]    >= min_sup) &
        (df["confidence"] >= min_conf) &
        (df["lift"]       >= min_lift)
    ].copy()

    filtered["Rule"] = filtered["antecedents"] + " → " + filtered["consequents"]
    display_cols = ["Rule", "support", "confidence", "lift"]
    st.dataframe(
        filtered[display_cols].sort_values("lift", ascending=False).round(5).reset_index(drop=True),
        use_container_width=True, hide_index=True,
    )

    st.markdown(f"**{len(filtered)}** rule(s) match current filters.")
    st.download_button("⬇️ Export Filtered Rules",
                       filtered.to_csv(index=False).encode(),
                       "filtered_rules.csv", "text/csv")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────────────────────
    st.markdown(section_header("📈", "Rule Visualisations"), unsafe_allow_html=True)
    # Support vs Confidence scatter (sized by Lift)
    rule_labels = df["antecedents"] + " → " + df["consequents"]
    fig_sc = go.Figure(go.Scatter(
        x=df["support"],
        y=df["confidence"],
        mode="markers+text",
        text=rule_labels,
        textposition="top center",
        textfont=dict(color=COLORS["muted"], size=9),
        marker=dict(
            size=df["lift"] * 25,
            color=df["lift"],
            colorscale="Plasma",
            showscale=True,
            colorbar=dict(
                title=dict(text="Lift", font=dict(color=COLORS["muted"])),
                thickness=12,
                tickfont=dict(color=COLORS["muted"]),
            ),
            opacity=0.85,
            line=dict(color="white", width=1),
        ),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Support: %{x:.4f}<br>"
            "Confidence: %{y:.4f}<br>"
            "Lift: %{marker.color:.4f}<extra></extra>"
        ),
    ))
    fig_sc.update_layout(**dark_layout("Support vs Confidence (size = Lift)", height=420))
    st.plotly_chart(fig_sc, use_container_width=True)


    # ── Metric comparison bar charts ──────────────────────────────────────────
    st.markdown("#### 📊 Rule Metrics Comparison")
    df2 = df.copy()
    df2["Rule"] = df2["antecedents"] + " → " + df2["consequents"]

    metrics_sel = st.selectbox("Select Metric", ["support", "confidence", "lift"], key="arm_metric")
    fig_metric = go.Figure(go.Bar(
        x=df2["Rule"],
        y=df2[metrics_sel],
        marker=dict(
            color=df2[metrics_sel],
            colorscale=[[0, COLORS["surface"]], [1, COLORS["primary"]]],
            showscale=False,
            line=dict(color="rgba(255,255,255,0.05)", width=0.5),
        ),
        hovertemplate="<b>%{x}</b><br>" + metrics_sel + ": %{y:.5f}<extra></extra>",
    ))
    fig_metric.update_layout(**dark_layout(f"{metrics_sel.capitalize()} per Rule", height=360))
    st.plotly_chart(fig_metric, use_container_width=True)

    # ── Insights ──────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(section_header("💡", "Business Insights"), unsafe_allow_html=True)
    best_rule = df.loc[df["lift"].idxmax()]
    ic1, ic2 = st.columns(2)
    with ic1:
        st.markdown(insight_card(
            "🏆 Strongest Association",
            f'Rule: **{best_rule["antecedents"]} → {best_rule["consequents"]}** '
            f'(Lift = {best_rule["lift"]:.4f}, Conf = {best_rule["confidence"]:.4f}). '
            "This aircraft-to-cancellation link is actionable for maintenance scheduling."),
            unsafe_allow_html=True)
    with ic2:
        st.markdown(insight_card(
            "📌 Operational Pattern",
            f"All discovered rules link specific aircraft types to Cancelled status — "
            f"B777 and A380 show the highest lift scores, suggesting fleet-specific reliability issues."),
            unsafe_allow_html=True)

    # ── Theory Expanders ──────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(section_header("📚", "Concepts & Algorithms"), unsafe_allow_html=True)
    for term, explanation in EXPLANATIONS.items():
        with st.expander(f"📖 What is **{term}**?"):
            st.markdown(f"```\n{explanation}\n```")
