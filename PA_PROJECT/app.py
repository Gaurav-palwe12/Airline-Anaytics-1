"""
✈️ Airline Operations Analytics & Prediction System
Main Streamlit Application Entry Point

Run with:  streamlit run app.py
"""

import streamlit as st

# ── Page config must be FIRST Streamlit call ─────────────────────────────────
st.set_page_config(
    page_title="Airline Ops Intelligence",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "✈️ Airline Operations Analytics & Prediction System — Final Year Project Dashboard",
    },
)

# ── Imports ───────────────────────────────────────────────────────────────────
from utils.styles import inject_css
from utils.data_loader import get_file_status
import pages_modules.home              as pg_home
import pages_modules.data_analytics    as pg_data
import pages_modules.association_rules as pg_arm
import pages_modules.classification    as pg_clf
import pages_modules.clustering        as pg_clust
import pages_modules.ann               as pg_ann
import pages_modules.business_analytics as pg_biz
import pages_modules.viz_hub           as pg_viz

# ── Navigation registry ───────────────────────────────────────────────────────
PAGES = {
    "🏠  Home Dashboard":          pg_home,
    "🔬  Data Analytics":          pg_data,
    "🔗  Association Rules":       pg_arm,
    "🎯  Classification":          pg_clf,
    "🔵  Clustering":              pg_clust,
    "🧠  ANN Predictor":           pg_ann,
    "📡  Business Analytics":      pg_biz,
    "🎨  Visualisation Hub":       pg_viz,
}

FILE_LABELS = {
    "preprocessed":      "airlines_preprocessed.csv",
    "association_rules": "association_rules_output.csv",
    "classification":    "classification_results.csv",
    "clustering":        "clustering_results.csv",
    "feature_importance":"feature_importance.csv",
}


def render_sidebar() -> str:
    """Render sidebar navigation and return selected page name."""
    with st.sidebar:
        # ── Brand ─────────────────────────────────────────────────────────────
        st.markdown("""
        <div class="sidebar-brand">
            <div class="sidebar-brand-icon">✈️</div>
            <div class="sidebar-brand-title">Airline Operations<br>Intelligence</div>
            <div class="sidebar-brand-sub">AI Analytics Platform</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

        # ── Navigation ────────────────────────────────────────────────────────
        st.markdown("**🗂️ Navigation**", unsafe_allow_html=False)
        selected = st.radio(
            "Navigate",
            list(PAGES.keys()),
            label_visibility="collapsed",
        )

        st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

        # ── Data file status ──────────────────────────────────────────────────
        st.markdown("**📁 Data Files**")
        status = get_file_status()
        for key, label in FILE_LABELS.items():
            exists, _ = status[key]
            icon = "🟢" if exists else "🔴"
            color = "#00E396" if exists else "#FF6B6B"
            st.markdown(
                f'<span style="font-size:0.75rem;color:{color}">{icon} {label}</span>',
                unsafe_allow_html=True,
            )

        st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

        # ── Project info ──────────────────────────────────────────────────────
        st.markdown("""
        <div style="font-size:0.72rem;color:#64748B;line-height:1.7;padding:0 0.2rem">
            <b style="color:#94A3B8">Project:</b> Airline Operations Analytics<br>
            <b style="color:#94A3B8">Modules:</b> 7 Analytics Sections<br>
            <b style="color:#94A3B8">Records:</b> 68,413 Flights<br>
            <b style="color:#94A3B8">Models:</b> LR · DT · RF · SVM · ANN<br>
            <b style="color:#94A3B8">Stack:</b> Python · Streamlit · Plotly
        </div>
        """, unsafe_allow_html=True)

    return selected


def main():
    inject_css()
    selected = render_sidebar()

    # ── Route to page ─────────────────────────────────────────────────────────
    page_module = PAGES[selected]
    with st.spinner("Loading…"):
        page_module.render()


if __name__ == "__main__":
    main()
