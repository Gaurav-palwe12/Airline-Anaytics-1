"""
Page 5 – Clustering Module
K-Means, Hierarchical, elbow, silhouette, PCA, cluster profiling.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from sklearn.cluster import KMeans as _KMeans

from utils.styles import inject_css, section_header, insight_card
from utils.charts import COLORS, QUAL_PALETTE, dark_layout, pie_chart, scatter_3d
from utils.data_loader import load_clustering


def render():
    inject_css()
    st.markdown(section_header("🔵", "Clustering Analysis", "MODULE 4"), unsafe_allow_html=True)

    df = load_clustering()
    if df is None:
        st.error("Clustering results file not found.")
        return

    kmeans_k  = df["KMeans_Cluster"].nunique()
    hier_k    = df["Hier_Cluster"].nunique()

    feature_cols = [c for c in df.columns if c not in
                    ["AircraftID", "Model", "KMeans_Cluster", "Hier_Cluster", "Model_encoded"]]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📊 Total Aircraft",      f"{len(df):,}")
    m2.metric("🔵 K-Means Clusters",    f"{kmeans_k}")
    m3.metric("🌳 Hierarchical Groups", f"{hier_k}")
    m4.metric("📐 Features Used",       f"{len(feature_cols)}")
    st.markdown("<br>", unsafe_allow_html=True)

    tab1, tab5 = st.tabs([
        "📊 Overview", "🌳 Hierarchical",
    ])

    # ── TAB 1: Overview ───────────────────────────────────────────────────────
    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            km_counts = df["KMeans_Cluster"].value_counts().sort_index()
            st.plotly_chart(pie_chart(
                [f"Cluster {i}" for i in km_counts.index], km_counts.values.tolist(),
                "K-Means Distribution", height=340), use_container_width=True)
        with c2:
            hc_counts = df["Hier_Cluster"].value_counts().sort_index()
            st.plotly_chart(pie_chart(
                [f"Group {i}" for i in hc_counts.index], hc_counts.values.tolist(),
                "Hierarchical Distribution", height=340), use_container_width=True)

        km_bar_df = pd.DataFrame({"Cluster": [f"Cluster {i}" for i in km_counts.index],
                                   "Count": km_counts.values})
        fig_bar = go.Figure(go.Bar(
            x=km_bar_df["Cluster"], y=km_bar_df["Count"],
            marker=dict(color=QUAL_PALETTE[:len(km_bar_df)],
                        line=dict(color="rgba(255,255,255,0.05)", width=0.5)),
            hovertemplate="<b>%{x}</b><br>Aircraft: %{y:,}<extra></extra>",
        ))
        fig_bar.update_layout(**dark_layout("K-Means Cluster Sizes", height=320))
        st.plotly_chart(fig_bar, use_container_width=True)



    # ── TAB 5: Hierarchical ───────────────────────────────────────────────────
    with tab5:
        hc_prof = df.groupby("Hier_Cluster")[feature_cols].mean().round(3)
        hc_prof.index = [f"Group {i}" for i in hc_prof.index]
        st.dataframe(hc_prof.reset_index(), use_container_width=True, hide_index=True)

        hc_sizes = df["Hier_Cluster"].value_counts().sort_index()
        fig_hc = go.Figure(go.Bar(
            x=[f"Group {i}" for i in hc_sizes.index], y=hc_sizes.values,
            marker=dict(color=QUAL_PALETTE[:len(hc_sizes)],
                        line=dict(color="rgba(255,255,255,0.05)", width=0.5)),
            hovertemplate="<b>%{x}</b><br>Count: %{y:,}<extra></extra>",
        ))
        fig_hc.update_layout(**dark_layout("Hierarchical Group Sizes", height=360))
        st.plotly_chart(fig_hc, use_container_width=True)

        # Dendrogram
        st.markdown("#### 🌳 Ward Linkage Dendrogram (sample of 50)")
        try:
            from scipy.cluster.hierarchy import linkage, dendrogram
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            s_hier = df[feature_cols].dropna().sample(min(50, len(df)), random_state=42)
            Z = linkage(StandardScaler().fit_transform(s_hier), method="ward")
            fig_d, ax = plt.subplots(figsize=(8, 4))
            fig_d.patch.set_facecolor("#0F0F1A")
            ax.set_facecolor("#1A1A2E")
            dendrogram(Z, ax=ax, color_threshold=0.7 * max(Z[:, 2]),
                       above_threshold_color="#94A3B8", leaf_rotation=90, leaf_font_size=7)
            ax.tick_params(colors="#94A3B8")
            ax.set_title("Ward Linkage Dendrogram", color="#E2E8F0", fontsize=11)
            for spine in ax.spines.values():
                spine.set_edgecolor("#ffffff14")
            plt.tight_layout()
            st.pyplot(fig_d, use_container_width=True)
            plt.close(fig_d)
        except ImportError:
            st.info("Install scipy for dendrogram: `pip install scipy`")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(section_header("💡", "Clustering Insights"), unsafe_allow_html=True)
        c0 = int((df["KMeans_Cluster"] == 0).sum())
        c1 = int((df["KMeans_Cluster"] == 1).sum())
        ic1, ic2 = st.columns(2)
        with ic1:
            st.markdown(insight_card(
                "🔵 Cluster 0 — Efficient Fleet",
                f"{c0:,} aircraft with lower fuel use and maintenance costs. "
                "Represent the operationally lean aircraft requiring minimal intervention."),
                unsafe_allow_html=True)
        with ic2:
            st.markdown(insight_card(
                "🔴 Cluster 1 — High-Cost Fleet",
                f"{c1:,} aircraft with higher utilisation and maintenance overhead. "
                "Priority targets for predictive maintenance and cost optimisation."),
                unsafe_allow_html=True)
