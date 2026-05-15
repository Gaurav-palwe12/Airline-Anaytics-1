"""
Global CSS injected into every page.
Dark glassmorphism theme with Inter font.
"""

GLOBAL_CSS = """
<style>
/* ── Import ─────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root Variables ─────────────────── */
:root {
    --bg-dark:     #0F0F1A;
    --bg-card:     #1A1A2E;
    --surface:     #16213E;
    --primary:     #6C63FF;
    --secondary:   #00D4FF;
    --accent:      #FF6B6B;
    --success:     #00E396;
    --warning:     #FEB019;
    --text:        #E2E8F0;
    --muted:       #94A3B8;
    --border:      rgba(255,255,255,0.08);
    --glow-primary: rgba(108,99,255,0.25);
    --glow-secondary: rgba(0,212,255,0.2);
}

/* ── App Background ─────────────────── */
.stApp {
    background: linear-gradient(135deg, #0F0F1A 0%, #1A1A2E 50%, #16213E 100%);
    font-family: 'Inter', sans-serif;
    color: var(--text);
}

/* ── Sidebar ────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D0D1F 0%, #1A1A2E 100%) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * {
    color: var(--text) !important;
}
[data-testid="stSidebarNav"] {
    padding-top: 1rem;
}

/* ── Hide default streamlit chrome ──── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* ── Scrollbar ──────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-dark); }
::-webkit-scrollbar-thumb { background: var(--primary); border-radius: 3px; }

/* ── Main content padding ───────────── */
.main .block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

/* ── Glass Card ─────────────────────── */
.glass-card {
    background: rgba(26,26,46,0.7);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.5rem;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.glass-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 40px rgba(108,99,255,0.15);
}

/* ── KPI Card ───────────────────────── */
.kpi-card {
    background: linear-gradient(135deg, rgba(26,26,46,0.9) 0%, rgba(22,33,62,0.9) 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.25rem 1.5rem;
    text-align: center;
    box-shadow: 0 4px 24px rgba(0,0,0,0.3);
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 16px 16px 0 0;
}
.kpi-card.primary::before  { background: linear-gradient(90deg, var(--primary), var(--secondary)); }
.kpi-card.success::before  { background: linear-gradient(90deg, var(--success), #00c9a7); }
.kpi-card.warning::before  { background: linear-gradient(90deg, var(--warning), #ff9f43); }
.kpi-card.accent::before   { background: linear-gradient(90deg, var(--accent), #ff9f43); }
.kpi-card.info::before     { background: linear-gradient(90deg, #775DD0, var(--secondary)); }
.kpi-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(108,99,255,0.2);
    border-color: var(--primary);
}
.kpi-icon   { font-size: 2rem; margin-bottom: 0.5rem; }
.kpi-value  { font-size: 2rem; font-weight: 800; color: var(--text); line-height: 1.1; }
.kpi-label  { font-size: 0.78rem; color: var(--muted); font-weight: 500; letter-spacing: 0.05em; text-transform: uppercase; margin-top: 0.35rem; }
.kpi-delta  { font-size: 0.75rem; font-weight: 600; margin-top: 0.4rem; }
.kpi-delta.up   { color: var(--success); }
.kpi-delta.down { color: var(--accent); }

/* ── Section Header ─────────────────── */
.section-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 1.5rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid var(--border);
}
.section-icon   { font-size: 1.5rem; }
.section-title  { font-size: 1.4rem; font-weight: 700; color: var(--text); margin: 0; }
.section-badge  {
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    color: white;
    font-size: 0.65rem;
    font-weight: 700;
    padding: 0.2rem 0.6rem;
    border-radius: 20px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* ── Hero Section ───────────────────── */
.hero-section {
    background: linear-gradient(135deg, rgba(108,99,255,0.15) 0%, rgba(0,212,255,0.1) 50%, rgba(255,107,107,0.08) 100%);
    border: 1px solid rgba(108,99,255,0.25);
    border-radius: 24px;
    padding: 3rem 2.5rem;
    text-align: center;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero-section::before {
    content: '';
    position: absolute;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle, rgba(108,99,255,0.08) 0%, transparent 60%);
    animation: pulse 4s ease-in-out infinite;
}
@keyframes pulse {
    0%, 100% { transform: scale(1); opacity: 1; }
    50%       { transform: scale(1.05); opacity: 0.7; }
}
.hero-title {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #ffffff 0%, var(--secondary) 50%, var(--primary) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.2;
    margin: 0 0 1rem;
}
.hero-subtitle {
    font-size: 1.1rem;
    color: var(--muted);
    font-weight: 400;
    max-width: 700px;
    margin: 0 auto 1.5rem;
    line-height: 1.6;
}
.hero-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    justify-content: center;
    margin-top: 1rem;
}
.hero-tag {
    background: rgba(108,99,255,0.15);
    border: 1px solid rgba(108,99,255,0.35);
    color: var(--secondary);
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    letter-spacing: 0.03em;
}

/* ── Insight Card ───────────────────── */
.insight-card {
    background: rgba(108,99,255,0.08);
    border: 1px solid rgba(108,99,255,0.2);
    border-left: 3px solid var(--primary);
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
}
.insight-card h4 { color: var(--text); font-size: 0.9rem; font-weight: 600; margin: 0 0 0.3rem; }
.insight-card p  { color: var(--muted); font-size: 0.82rem; margin: 0; line-height: 1.5; }

/* ── Status Pills ───────────────────── */
.status-pill {
    display: inline-block;
    padding: 0.2rem 0.7rem;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.pill-success { background: rgba(0,227,150,0.15); color: var(--success); border: 1px solid rgba(0,227,150,0.3); }
.pill-warning { background: rgba(254,176,25,0.15); color: var(--warning); border: 1px solid rgba(254,176,25,0.3); }
.pill-danger  { background: rgba(255,107,107,0.15); color: var(--accent);  border: 1px solid rgba(255,107,107,0.3); }
.pill-info    { background: rgba(0,212,255,0.15);   color: var(--secondary); border: 1px solid rgba(0,212,255,0.3); }

/* ── Tabs ───────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: rgba(26,26,46,0.5);
    border-radius: 12px;
    padding: 4px;
    border: 1px solid var(--border);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 0.5rem 1.2rem;
    font-weight: 500;
    color: var(--muted) !important;
    background: transparent !important;
    border: none !important;
    transition: all 0.2s ease;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, var(--primary), #5a52e0) !important;
    color: white !important;
    box-shadow: 0 4px 16px rgba(108,99,255,0.35);
}

/* ── Selectbox / Inputs ─────────────── */
.stSelectbox > div > div,
.stMultiSelect > div > div {
    background: rgba(26,26,46,0.8) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
}

/* ── Expander ───────────────────────── */
.streamlit-expanderHeader {
    background: rgba(26,26,46,0.6) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-weight: 500 !important;
}
.streamlit-expanderContent {
    background: rgba(15,15,26,0.5) !important;
    border: 1px solid var(--border) !important;
    border-top: none !important;
    color: var(--text) !important;
}

/* ── Dataframe ──────────────────────── */
.stDataFrame { border-radius: 10px; overflow: hidden; }
[data-testid="stDataFrameResizable"] { background: rgba(26,26,46,0.6) !important; }

/* ── Metrics ────────────────────────── */
[data-testid="stMetric"] {
    background: rgba(26,26,46,0.6);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem;
}
[data-testid="stMetricLabel"]  { color: var(--muted) !important; font-size: 0.78rem !important; text-transform: uppercase; letter-spacing: 0.05em; }
[data-testid="stMetricValue"]  { color: var(--text) !important; font-weight: 700 !important; }
[data-testid="stMetricDelta"]  { font-weight: 600 !important; }

/* ── Divider ────────────────────────── */
hr { border-color: var(--border) !important; margin: 1.5rem 0; }

/* ── Download button ────────────────── */
.stDownloadButton button {
    background: linear-gradient(135deg, var(--primary), #5a52e0) !important;
    border: none !important;
    border-radius: 8px !important;
    color: white !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}
.stDownloadButton button:hover {
    box-shadow: 0 6px 20px rgba(108,99,255,0.4) !important;
    transform: translateY(-1px);
}

/* ── Sidebar nav items ───────────────── */
.nav-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.6rem 0.9rem;
    border-radius: 10px;
    cursor: pointer;
    transition: all 0.2s ease;
    margin-bottom: 0.3rem;
    font-size: 0.9rem;
    font-weight: 500;
}
.nav-item:hover        { background: rgba(108,99,255,0.15); color: white !important; }
.nav-item.active       { background: linear-gradient(135deg, rgba(108,99,255,0.3), rgba(0,212,255,0.15)); border: 1px solid rgba(108,99,255,0.4); color: white !important; }
.nav-item .nav-icon    { font-size: 1.1rem; }
.nav-divider           { height: 1px; background: var(--border); margin: 0.75rem 0; }

/* ── Progress bars ──────────────────── */
.stProgress > div > div { background: linear-gradient(90deg, var(--primary), var(--secondary)) !important; border-radius: 4px; }

/* ── Sidebar logo / title ────────────── */
.sidebar-brand {
    text-align: center;
    padding: 1.5rem 1rem 1rem;
    margin-bottom: 0.5rem;
}
.sidebar-brand-icon  { font-size: 2.5rem; margin-bottom: 0.5rem; }
.sidebar-brand-title { font-size: 1rem; font-weight: 700; color: var(--text); line-height: 1.3; }
.sidebar-brand-sub   { font-size: 0.7rem; color: var(--muted); margin-top: 0.2rem; text-transform: uppercase; letter-spacing: 0.1em; }

/* ── File status ────────────────────── */
.file-status-ok  { color: var(--success); font-size: 0.78rem; }
.file-status-err { color: var(--accent);  font-size: 0.78rem; }

/* ── Responsive tweaks ───────────────── */
@media (max-width: 768px) {
    .hero-title  { font-size: 1.8rem; }
    .kpi-value   { font-size: 1.4rem; }
}
</style>
"""


def inject_css():
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def kpi_card(icon: str, value: str, label: str, delta: str = "",
             delta_up: bool = True, variant: str = "primary") -> str:
    delta_html = ""
    if delta:
        cls = "up" if delta_up else "down"
        arrow = "▲" if delta_up else "▼"
        delta_html = f'<div class="kpi-delta {cls}">{arrow} {delta}</div>'
    return f"""
    <div class="kpi-card {variant}">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-label">{label}</div>
        {delta_html}
    </div>"""


def section_header(icon: str, title: str, badge: str = "") -> str:
    badge_html = f'<span class="section-badge">{badge}</span>' if badge else ""
    return f"""
    <div class="section-header">
        <span class="section-icon">{icon}</span>
        <span class="section-title">{title}</span>
        {badge_html}
    </div>"""


def insight_card(title: str, body: str) -> str:
    return f"""
    <div class="insight-card">
        <h4>{title}</h4>
        <p>{body}</p>
    </div>"""
