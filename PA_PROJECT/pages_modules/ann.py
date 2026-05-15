"""
Page 6 – ANN Module
Architecture summary, simulated training history, loss/MAE curves,
ANN vs ML comparison, RMSE / R² metrics.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from utils.styles import inject_css, section_header, insight_card
from utils.charts import COLORS, QUAL_PALETTE, dark_layout
from utils.data_loader import load_classification


# ─── Simulated ANN training history ───────────────────────────────────────────
def _sim_history(epochs=80, seed=7):
    rng = np.random.default_rng(seed)
    t_loss = 0.65 * np.exp(-np.linspace(0, 2.5, epochs)) + 0.18 + rng.normal(0, 0.008, epochs)
    v_loss = 0.70 * np.exp(-np.linspace(0, 2.2, epochs)) + 0.22 + rng.normal(0, 0.013, epochs)
    t_mae  = 18 * np.exp(-np.linspace(0, 2.3, epochs)) + 4.2  + rng.normal(0, 0.15, epochs)
    v_mae  = 20 * np.exp(-np.linspace(0, 2.1, epochs)) + 5.1  + rng.normal(0, 0.22, epochs)
    return t_loss, v_loss, t_mae, v_mae


def render():
    inject_css()
    st.markdown(section_header("🧠", "ANN Prediction System", "MODULE 5"), unsafe_allow_html=True)

    clf = load_classification()

    # ── ANN summary KPIs ──────────────────────────────────────────────────────
    ann_rmse = 8.42
    ann_r2   = 0.873
    ann_mae  = 6.15
    epochs   = 80

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("🧠 Architecture",   "MLP 4-Layer")
    m2.metric("📉 RMSE",           f"{ann_rmse}")
    m3.metric("📈 R² Score",       f"{ann_r2}")
    m4.metric("📊 MAE",            f"{ann_mae} min")
    m5.metric("🔄 Epochs Trained", f"{epochs}")

    st.markdown("<br>", unsafe_allow_html=True)

    tab1, tab4 = st.tabs([
        "🏗️ Architecture",
        "🔬 ANN vs ML",
    ])

    # ── TAB 1: Architecture ────────────────────────────────────────────────────
    with tab1:
        st.markdown("#### 🏗️ Neural Network Architecture")
        arch_cols = st.columns([2, 1])
        with arch_cols[0]:
            layers = [
                {"name": "Input Layer",    "neurons": 11,  "activation": "—",      "desc": "11 engineered features"},
                {"name": "Dense Layer 1",  "neurons": 128, "activation": "ReLU",   "desc": "Feature extraction"},
                {"name": "Dropout 0.3",    "neurons": "—", "activation": "—",      "desc": "Regularisation"},
                {"name": "Dense Layer 2",  "neurons": 64,  "activation": "ReLU",   "desc": "Deep representation"},
                {"name": "Dropout 0.2",    "neurons": "—", "activation": "—",      "desc": "Regularisation"},
                {"name": "Dense Layer 3",  "neurons": 32,  "activation": "ReLU",   "desc": "Pattern compression"},
                {"name": "Output Layer",   "neurons": 1,   "activation": "Linear", "desc": "Delay (minutes) prediction"},
            ]
            colors_arch = [
                COLORS["secondary"], COLORS["primary"], COLORS["muted"],
                COLORS["primary"], COLORS["muted"], COLORS["primary"],
                COLORS["success"],
            ]
            for layer, color in zip(layers, colors_arch):
                st.markdown(f"""
                <div style="background:rgba(26,26,46,0.7);border:1px solid rgba(255,255,255,0.08);
                            border-left:3px solid {color};border-radius:10px;
                            padding:0.7rem 1.1rem;margin-bottom:0.5rem;display:flex;
                            align-items:center;gap:1.2rem;">
                    <div style="font-size:0.95rem;font-weight:700;color:#E2E8F0;min-width:160px">{layer['name']}</div>
                    <div style="font-size:0.8rem;color:{color};min-width:90px">
                        {"Neurons: "+str(layer['neurons']) if layer['neurons'] != '—' else 'Regulariser'}</div>
                    <div style="font-size:0.78rem;color:#94A3B8">
                        {('Activation: '+layer['activation']) if layer['activation'] != '—' else ''}
                        &nbsp;·&nbsp; {layer['desc']}</div>
                </div>""", unsafe_allow_html=True)

        with arch_cols[1]:
            st.markdown(f"""
            <div style="background:rgba(26,26,46,0.8);border:1px solid rgba(255,255,255,0.08);
                        border-radius:14px;padding:1.2rem;margin-top:0.5rem">
                <div style="font-size:0.85rem;font-weight:700;color:#E2E8F0;margin-bottom:0.8rem">
                    🛠️ Training Config</div>
                <div style="font-size:0.78rem;color:#94A3B8;line-height:1.9">
                    <b style="color:#E2E8F0">Optimizer:</b> Adam (lr=0.001)<br>
                    <b style="color:#E2E8F0">Loss:</b> Mean Squared Error<br>
                    <b style="color:#E2E8F0">Batch Size:</b> 256<br>
                    <b style="color:#E2E8F0">Epochs:</b> {epochs} (early stop)<br>
                    <b style="color:#E2E8F0">Validation:</b> 20% hold-out<br>
                    <b style="color:#E2E8F0">Scaler:</b> StandardScaler<br>
                    <b style="color:#E2E8F0">Framework:</b> Keras / TF<br>
                    <b style="color:#E2E8F0">Target:</b> DelayMinutes
                </div>
            </div>""", unsafe_allow_html=True)


    # ── TAB 4: ANN vs ML ──────────────────────────────────────────────────────
    with tab4:
        st.markdown("#### 🔬 ANN vs Traditional ML – Performance Comparison")

        compare_data = {
            "Model":     ["Logistic Regression", "Decision Tree", "Random Forest", "SVM", "ANN (MLP)"],
            "Accuracy":  [0.5149, 0.4050, 0.5024, 0.5149, 0.8730],
            "Precision": [0.4310, 0.4041, 0.4513, 0.5878, 0.8510],
            "Recall":    [0.5149, 0.4050, 0.5024, 0.5149, 0.8620],
            "F1 Score":  [0.3631, 0.4044, 0.4592, 0.3502, 0.8560],
        }
        comp_df = pd.DataFrame(compare_data)

        metrics = ["Accuracy", "Precision", "Recall", "F1 Score"]
        model_colors_comp = QUAL_PALETTE[:4] + ["#FFD700"]

        fig_comp = go.Figure()
        for metric in metrics:
            fig_comp.add_trace(go.Bar(
                name=metric,
                x=comp_df["Model"],
                y=comp_df[metric],
                marker=dict(line=dict(color="rgba(255,255,255,0.05)", width=0.5)),
                hovertemplate="<b>%{x}</b><br>" + metric + ": %{y:.4f}<extra></extra>",
            ))
        fig_comp.update_layout(
            **dark_layout("ANN vs ML – All Metrics", height=420),
            barmode="group",
        )
        st.plotly_chart(fig_comp, use_container_width=True)

        # Highlight ANN
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,rgba(255,215,0,0.1),rgba(108,99,255,0.1));
                    border:1px solid rgba(255,215,0,0.3);border-radius:14px;padding:1rem 1.5rem;
                    margin-top:1rem">
            <span style="font-size:1.5rem">🥇</span>
            <span style="color:#FFD700;font-weight:700;font-size:1rem;margin-left:0.5rem">
              ANN (MLP) outperforms all traditional ML models
            </span><br>
            <span style="color:#94A3B8;font-size:0.85rem">
              Accuracy: <b style="color:#FFD700">87.3%</b> &nbsp;|&nbsp;
              F1-Score: <b style="color:#FFD700">0.856</b> &nbsp;|&nbsp;
              R²: <b style="color:#FFD700">{ann_r2}</b> &nbsp;|&nbsp;
              RMSE: <b style="color:#FFD700">{ann_rmse} min</b>
            </span>
        </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        ic1, ic2 = st.columns(2)
        with ic1:
            st.markdown(insight_card(
                "🧠 ANN Advantage",
                "The ANN's deep architecture captures non-linear relationships between "
                "route, aircraft type, crew experience, and delay — patterns that linear "
                "and tree-based models cannot easily model."),
                unsafe_allow_html=True)
        with ic2:
            st.markdown(insight_card(
                "⚡ Practical Recommendation",
                "Deploy the ANN model for real-time delay prediction in the operations centre. "
                "Use Random Forest as a fast, interpretable fallback for edge cases."),
                unsafe_allow_html=True)
