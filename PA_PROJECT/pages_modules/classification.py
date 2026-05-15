"""
Page 4 – Classification Module (Plotly 6.x compatible)
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from utils.styles import inject_css, section_header, insight_card
from utils.charts import COLORS, QUAL_PALETTE, dark_layout, pie_chart
from utils.data_loader import load_classification, load_feature_importance

MODEL_COLORS = {
    "Logistic Regression": QUAL_PALETTE[0],
    "Decision Tree":       QUAL_PALETTE[1],
    "Random Forest":       QUAL_PALETTE[2],
    "SVM":                 QUAL_PALETTE[3],
}
MODEL_ICONS = {
    "Logistic Regression": "📉",
    "Decision Tree":       "🌳",
    "Random Forest":       "🌲",
    "SVM":                 "🔷",
}


def _hex_to_rgba(hex_color: str, alpha: float = 0.1) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def render():
    inject_css()
    st.markdown(section_header("🎯", "Classification Models", "MODULE 3"), unsafe_allow_html=True)

    clf = load_classification()
    fi  = load_feature_importance()
    if clf is None:
        st.error("Classification results file not found.")
        return

    metrics = ["Accuracy", "Precision", "Recall", "F1 Score"]
    best_idx   = clf["F1 Score"].idxmax()
    best_model = clf.loc[best_idx, "Model"]
    best_f1    = clf.loc[best_idx, "F1 Score"]
    best_acc   = clf.loc[best_idx, "Accuracy"]

    st.markdown(f"""
    <div style="background:linear-gradient(135deg,rgba(0,227,150,0.12),rgba(108,99,255,0.12));
                border:1px solid rgba(0,227,150,0.3);border-radius:14px;padding:1rem 1.5rem;
                margin-bottom:1.5rem;display:flex;align-items:center;gap:1rem;">
        <span style="font-size:2rem">🏆</span>
        <div>
            <div style="font-size:1rem;font-weight:700;color:#E2E8F0;">Best Model: {MODEL_ICONS.get(best_model,'')} {best_model}</div>
            <div style="color:#94A3B8;font-size:0.85rem;">F1-Score: <b style="color:#00E396">{best_f1:.4f}</b> &nbsp;|&nbsp; Accuracy: <b style="color:#00E396">{best_acc:.4f}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    m_cols = st.columns(4)
    for col, model_row in zip(m_cols, clf.itertuples()):
        mname   = model_row.Model
        icon    = MODEL_ICONS.get(mname, "🤖")
        is_best = mname == best_model
        border  = "rgba(0,227,150,0.5)" if is_best else "rgba(255,255,255,0.08)"
        val_col = "#00E396" if is_best else "#6C63FF"
        badge   = '<div style="font-size:0.65rem;background:rgba(0,227,150,0.15);color:#00E396;border-radius:10px;padding:0.15rem 0.5rem;margin-top:0.4rem;display:inline-block">⭐ Best</div>' if is_best else ""
        col.markdown(f"""
        <div style="background:rgba(26,26,46,0.8);border:1px solid {border};border-radius:14px;
                    padding:1rem;text-align:center;">
            <div style="font-size:1.5rem">{icon}</div>
            <div style="font-size:0.9rem;font-weight:700;color:#E2E8F0;margin:0.3rem 0">{mname}</div>
            <div style="font-size:1.4rem;font-weight:800;color:{val_col}">{model_row.Accuracy:.3f}</div>
            <div style="font-size:0.7rem;color:#94A3B8;text-transform:uppercase;letter-spacing:0.05em">Accuracy</div>
            {badge}
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    tab1, tab3, tab4 = st.tabs([
        "📊 Model Comparison",
        "⭐ Feature Importance", "📋 Reports",
    ])

    # ── TAB 1 ─────────────────────────────────────────────────────────────────
    with tab1:
        fig_group = go.Figure()
        for metric in metrics:
            fig_group.add_trace(go.Bar(
                name=metric, x=clf["Model"], y=clf[metric],
                marker=dict(line=dict(color="rgba(255,255,255,0.05)", width=0.5)),
                hovertemplate="<b>%{x}</b><br>" + metric + ": %{y:.4f}<extra></extra>",
            ))
        fig_group.update_layout(**dark_layout("All Models – All Metrics", height=420), barmode="group")
        st.plotly_chart(fig_group, use_container_width=True)

        # Radar
        st.markdown("#### 🕸️ Radar Comparison")
        fig_radar = go.Figure()
        for _, row in clf.iterrows():
            mname = row["Model"]
            vals  = [row[m] for m in metrics] + [row[metrics[0]]]
            cats  = metrics + [metrics[0]]
            fill  = _hex_to_rgba(MODEL_COLORS.get(mname, COLORS["primary"]), 0.1)
            fig_radar.add_trace(go.Scatterpolar(
                r=vals, theta=cats, fill="toself", name=mname,
                line=dict(color=MODEL_COLORS.get(mname, COLORS["primary"]), width=2),
                fillcolor=fill,
                opacity=0.85,
            ))
        fig_radar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            polar=dict(
                bgcolor="rgba(26,26,46,0.5)",
                radialaxis=dict(visible=True, range=[0, 1], color=COLORS["muted"],
                                gridcolor="rgba(255,255,255,0.08)"),
                angularaxis=dict(color=COLORS["text"], gridcolor="rgba(255,255,255,0.08)"),
            ),
            legend=dict(font=dict(color=COLORS["text"])),
            title=dict(text="Model Performance Radar", font=dict(color=COLORS["text"], size=15)),
            height=420, margin=dict(l=60, r=60, t=60, b=40),
        )
        st.plotly_chart(fig_radar, use_container_width=True)



    # ── TAB 3 ─────────────────────────────────────────────────────────────────
    with tab3:
        if fi is None:
            st.info("Feature importance file not found.")
        else:
            fi_sorted = fi.sort_values("Importance", ascending=True)
            fig_fi = go.Figure(go.Bar(
                x=fi_sorted["Importance"], y=fi_sorted["Feature"],
                orientation="h",
                marker=dict(
                    color=fi_sorted["Importance"],
                    colorscale=[[0, COLORS["surface"]], [1, COLORS["primary"]]],
                    showscale=True,
                    colorbar=dict(
                        title=dict(text="Importance", font=dict(color=COLORS["muted"])),
                        thickness=12, tickfont=dict(color=COLORS["muted"]),
                    ),
                    line=dict(color="rgba(255,255,255,0.05)", width=0.5),
                ),
                hovertemplate="<b>%{y}</b><br>Importance: %{x:.6f}<extra></extra>",
            ))
            fig_fi.update_layout(**dark_layout("Random Forest – Feature Importance", height=460))
            st.plotly_chart(fig_fi, use_container_width=True)

            top5 = fi.sort_values("Importance", ascending=False).head(5)
            st.plotly_chart(pie_chart(top5["Feature"].tolist(), top5["Importance"].tolist(),
                                      "Top 5 Features", height=360), use_container_width=True)

    # ── TAB 4 ─────────────────────────────────────────────────────────────────
    with tab4:
        display = clf.copy()
        display[metrics] = display[metrics].round(4)
        st.dataframe(display, use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download Results",
                           clf.to_csv(index=False).encode(),
                           "classification_results.csv", "text/csv")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(section_header("💡", "Model Insights"), unsafe_allow_html=True)
        ic1, ic2 = st.columns(2)
        with ic1:
            st.markdown(insight_card("🏆 Recommended Model",
                f"{best_model} achieved the best F1-Score ({best_f1:.4f}), "
                "balancing precision and recall across all flight status classes."),
                unsafe_allow_html=True)
        with ic2:
            worst = clf.loc[clf["F1 Score"].idxmin(), "Model"]
            st.markdown(insight_card("⚠️ Model to Revisit",
                f"{worst} performed worst on F1-Score. Consider SMOTE class balancing "
                "or hyperparameter tuning to improve results."),
                unsafe_allow_html=True)
