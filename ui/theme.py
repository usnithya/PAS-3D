import html
import streamlit as st


# ============================================================
# PAS-3D CLINICAL MEDICAL WORKSTATION THEME
# ============================================================

def apply_theme():
    """
    Apply a unified clinical PACS-inspired dark medical workstation
    theme throughout the PAS-3D application.
    """

    st.set_page_config(
        page_title="PAS-3D | Clinical MRI Workstation",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        :root {
            --bg-canvas: #070B12;
            --bg-sidebar: #0B121F;
            --bg-card: #101A2B;
            --bg-card-elevated: #142136;
            --bg-viewport: #04070D;
            --border-subtle: #1D2C44;
            --border-strong: #2E476E;
            --accent-primary: #0EA5E9;
            --accent-primary-hover: #0284C7;
            --accent-cyan: #38BDF8;
            --accent-teal: #14B8A6;
            --text-primary: #F1F5F9;
            --text-secondary: #94A3B8;
            --text-muted: #64748B;
            --plane-axial: #EF4444;
            --plane-coronal: #10B981;
            --plane-sagittal: #F59E0B;
            --plane-3d: #8B5CF6;
        }

        /* =========================================
           MAIN APPLICATION CANVAS
        ========================================= */

        html, body, [class*="css"], .stApp {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background-color: var(--bg-canvas);
            color: var(--text-primary);
        }

        .stApp {
            background: radial-gradient(circle at 15% 0%, #0D1829 0%, #070B12 52%);
        }

        header[data-testid="stHeader"] {
            background: rgba(7, 11, 18, 0.72);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid rgba(29, 44, 68, 0.5);
        }

        .block-container {
            padding-top: 3.4rem !important;
            padding-bottom: 2rem !important;
            padding-left: 1.6rem !important;
            padding-right: 1.6rem !important;
            max-width: 100% !important;
        }

        /* =========================================
           TYPOGRAPHY
        ========================================= */

        h1, h2, h3, h4 {
            color: var(--text-primary) !important;
            font-weight: 600;
            letter-spacing: -0.015em;
        }

        p, label, span {
            color: inherit;
        }

        [data-testid="stCaptionContainer"] {
            color: var(--text-secondary);
            font-size: 0.82rem;
        }

        code, pre, .mono {
            font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace !important;
        }

        /* =========================================
           SIDEBAR WORKSTATION PANEL
        ========================================= */

        section[data-testid="stSidebar"] {
            background-color: var(--bg-sidebar);
            border-right: 1px solid var(--border-subtle);
        }

        section[data-testid="stSidebar"] > div:first-child {
            padding-top: 1rem;
        }

        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: var(--text-primary) !important;
            font-size: 0.92rem !important;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            font-weight: 600;
            margin-top: 0.4rem;
            margin-bottom: 0.45rem;
        }

        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label {
            color: #CBD5E1;
        }

        /* Navigation Radio styled as workstation menu */
        section[data-testid="stSidebar"] [data-testid="stRadio"] > label {
            font-size: 0.72rem !important;
            font-weight: 600 !important;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--text-muted) !important;
            margin-bottom: 0.35rem;
        }

        section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {
            gap: 4px;
        }

        section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 8px;
            padding: 8px 11px;
            margin: 0;
            transition: background-color 0.16s ease, border-color 0.16s ease;
            cursor: pointer;
        }

        section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {
            background-color: rgba(14, 165, 233, 0.08);
            border-color: rgba(56, 189, 248, 0.22);
        }

        section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {
            background-color: rgba(14, 165, 233, 0.14);
            border-color: rgba(56, 189, 248, 0.45);
            box-shadow: inset 3px 0 0 var(--accent-cyan);
        }

        section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label p {
            font-size: 0.88rem !important;
            font-weight: 500 !important;
            color: var(--text-primary) !important;
        }

        /* =========================================
           TOP WORKSTATION HEADER BAR
        ========================================= */

        .pas-topbar {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 18px;
            background: linear-gradient(125deg, #091324 0%, #102544 55%, #0B192E 100%);
            border: 1px solid #2A4B7C;
            border-left: 6px solid #38BDF8;
            border-radius: 12px;
            padding: 22px 28px;
            margin-bottom: 22px;
            box-shadow: 0 8px 28px rgba(2, 132, 199, 0.16), 0 4px 16px rgba(0, 0, 0, 0.45);
        }

        .pas-brand-group {
            display: flex;
            align-items: center;
            gap: 18px;
        }

        .pas-emblem {
            width: 54px;
            height: 54px;
            border-radius: 12px;
            background: linear-gradient(135deg, rgba(14, 165, 233, 0.26), rgba(20, 184, 166, 0.22));
            border: 1px solid rgba(56, 189, 248, 0.55);
            box-shadow: 0 0 18px rgba(56, 189, 248, 0.18);
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }

        .pas-brand-eyebrow {
            color: #38BDF8;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            margin-bottom: 3px;
        }

        .pas-brand-title {
            color: #FFFFFF;
            font-size: 2.05rem;
            font-weight: 800;
            letter-spacing: 0.03em;
            line-height: 1.1;
            margin: 0;
        }

        .pas-brand-sub {
            color: #CBD5E1;
            font-size: 0.94rem;
            font-weight: 400;
            margin: 5px 0 0 0;
        }

        .pas-status-strip {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 9px;
        }

        .pas-pill {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.03em;
            border: 1px solid var(--border-strong);
            background: rgba(11, 18, 31, 0.88);
            color: #CBD5E1;
            font-variant-numeric: tabular-nums;
        }

        .pas-pill-ready {
            border-color: rgba(45, 212, 191, 0.55);
            background: rgba(20, 184, 166, 0.15);
            color: #5EEAD4;
        }

        .pas-pill-research {
            border-color: rgba(56, 189, 248, 0.45);
            background: rgba(14, 165, 233, 0.14);
            color: #7DD3FC;
        }

        .pas-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background-color: #475569;
            display: inline-block;
        }

        .pas-dot-ready {
            background-color: #2DD4BF;
            box-shadow: 0 0 6px rgba(45, 212, 191, 0.7);
        }

        /* =========================================
           PAGE & SECTION HEADERS
        ========================================= */

        .pas-page-header {
            display: flex;
            flex-wrap: wrap;
            align-items: flex-end;
            justify-content: space-between;
            gap: 10px;
            padding-bottom: 10px;
            margin-bottom: 16px;
            border-bottom: 1px solid var(--border-subtle);
        }

        .pas-page-eyebrow {
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            color: var(--accent-cyan);
            margin-bottom: 3px;
        }

        .pas-page-title {
            font-size: 1.48rem;
            font-weight: 700;
            color: var(--text-primary);
            margin: 0;
            line-height: 1.2;
        }

        .pas-page-subtitle {
            color: var(--text-secondary);
            font-size: 0.86rem;
            margin-top: 4px;
        }

        .pas-page-badge {
            font-size: 0.72rem;
            font-weight: 600;
            color: #93C5FD;
            background: rgba(30, 58, 138, 0.28);
            border: 1px solid rgba(59, 130, 246, 0.35);
            padding: 4px 10px;
            border-radius: 6px;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }

        .pas-section-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-left: 3px solid var(--accent-primary);
            padding-left: 10px;
            margin-top: 6px;
            margin-bottom: 12px;
        }

        .pas-section-title {
            font-size: 0.98rem;
            font-weight: 600;
            color: var(--text-primary);
            letter-spacing: 0.01em;
        }

        .pas-section-sub {
            font-size: 0.78rem;
            color: var(--text-secondary);
            margin-top: 2px;
        }

        /* =========================================
           CARDS & CONTAINERS
        ========================================= */

        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: var(--bg-card);
            border: 1px solid var(--border-subtle) !important;
            border-radius: 10px !important;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.25);
        }

        .pas-card {
            background-color: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 16px 18px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.22);
            margin-bottom: 12px;
        }

        .pas-kv-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.84rem;
            font-variant-numeric: tabular-nums;
        }

        .pas-kv-table tr {
            border-bottom: 1px solid rgba(29, 44, 68, 0.7);
        }

        .pas-kv-table tr:last-child {
            border-bottom: none;
        }

        .pas-kv-table td {
            padding: 7px 4px;
        }

        .pas-kv-label {
            color: var(--text-secondary);
            font-weight: 500;
        }

        .pas-kv-val {
            color: var(--text-primary);
            font-family: 'JetBrains Mono', ui-monospace, monospace;
            text-align: right;
            font-weight: 500;
        }

        /* =========================================
           BUTTONS
        ========================================= */

        .stButton > button,
        .stDownloadButton > button {
            border-radius: 8px;
            padding: 0.5rem 1.1rem;
            font-weight: 600;
            font-size: 0.88rem;
            min-height: 40px;
            transition: all 0.18s ease;
        }

        .stButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"],
        .stDownloadButton > button {
            background: linear-gradient(180deg, #0EA5E9 0%, #0284C7 100%);
            color: #FFFFFF;
            border: 1px solid #38BDF8;
            box-shadow: 0 2px 8px rgba(14, 165, 233, 0.25);
        }

        .stButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover,
        .stDownloadButton > button:hover {
            background: linear-gradient(180deg, #38BDF8 0%, #0EA5E9 100%);
            color: #FFFFFF;
            border-color: #7DD3FC;
        }

        .stButton > button[kind="secondary"] {
            background-color: #132035;
            color: #E2E8F0;
            border: 1px solid #2A4063;
        }

        .stButton > button[kind="secondary"]:hover {
            background-color: #192A45;
            border-color: var(--accent-primary);
            color: #FFFFFF;
        }

        .stButton > button:focus {
            box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.5);
        }

        /* =========================================
           METRIC CARDS
        ========================================= */

        [data-testid="stMetric"] {
            background: linear-gradient(160deg, #111D30 0%, #0C1524 100%);
            border: 1px solid var(--border-subtle);
            border-top: 2px solid rgba(56, 189, 248, 0.45);
            padding: 13px 15px;
            border-radius: 9px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.22);
        }

        [data-testid="stMetricLabel"] {
            color: var(--text-secondary) !important;
            font-size: 0.76rem !important;
            font-weight: 600 !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        [data-testid="stMetricValue"] {
            color: #F8FAFC !important;
            font-size: 1.38rem !important;
            font-weight: 700 !important;
            font-variant-numeric: tabular-nums;
        }

        /* =========================================
           RADIOLOGY VIEWPORTS (2D / 3D PANELS)
        ========================================= */

        .pacs-viewport-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 7px 11px;
            font-size: 0.77rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            color: #F8FAFC;
            border-radius: 7px 7px 0 0;
            border: 1px solid var(--border-subtle);
            border-bottom: none;
            font-variant-numeric: tabular-nums;
        }

        .pacs-axial {
            background: linear-gradient(90deg, rgba(239, 68, 68, 0.22) 0%, #101A2B 70%);
            border-left: 4px solid var(--plane-axial);
        }

        .pacs-coronal {
            background: linear-gradient(90deg, rgba(16, 185, 129, 0.22) 0%, #101A2B 70%);
            border-left: 4px solid var(--plane-coronal);
        }

        .pacs-sagittal {
            background: linear-gradient(90deg, rgba(245, 158, 11, 0.22) 0%, #101A2B 70%);
            border-left: 4px solid var(--plane-sagittal);
        }

        .pacs-3d {
            background: linear-gradient(90deg, rgba(139, 92, 246, 0.24) 0%, #101A2B 70%);
            border-left: 4px solid var(--plane-3d);
        }

        .pacs-slice-badge {
            font-family: 'JetBrains Mono', ui-monospace, monospace;
            font-size: 0.72rem;
            font-weight: 600;
            padding: 2px 8px;
            border-radius: 4px;
            background: rgba(7, 11, 18, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.22);
            color: #E2E8F0;
        }

        .pacs-viewport-footer {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 5px 11px;
            font-size: 0.71rem;
            color: var(--text-secondary);
            background: #0A111D;
            border: 1px solid var(--border-subtle);
            border-top: none;
            border-radius: 0 0 7px 7px;
            font-family: 'JetBrains Mono', ui-monospace, monospace;
        }

        [data-testid="stImage"] {
            background: var(--bg-viewport);
            border-left: 1px solid var(--border-subtle);
            border-right: 1px solid var(--border-subtle);
            padding: 2px;
        }

        [data-testid="stPlotlyChart"] {
            background: var(--bg-viewport);
            border: 1px solid var(--border-subtle);
            border-radius: 7px;
            overflow: hidden;
        }

        /* =========================================
           FILE UPLOADER
        ========================================= */

        [data-testid="stFileUploader"] {
            background-color: #0D1626;
            border: 1px dashed #2E5280;
            border-radius: 10px;
            padding: 10px 12px;
            transition: border-color 0.2s ease;
        }

        [data-testid="stFileUploader"]:hover {
            border-color: var(--accent-cyan);
        }

        [data-testid="stFileUploader"] section {
            background-color: transparent;
        }

        [data-testid="stFileUploader"] button {
            background-color: #15253E;
            color: #E2E8F0;
            border: 1px solid #2D4A73;
        }

        /* =========================================
           INPUTS, SELECTS, TABS, EXPANDERS
        ========================================= */

        .stTextInput input,
        .stNumberInput input,
        .stTextArea textarea {
            background-color: #0C1524 !important;
            color: var(--text-primary) !important;
            border-radius: 7px;
            border: 1px solid var(--border-subtle) !important;
        }

        .stSelectbox div[data-baseweb="select"] {
            background-color: #0C1524;
            border-radius: 7px;
            border-color: var(--border-subtle);
        }

        [data-baseweb="popover"],
        [data-baseweb="menu"] {
            background-color: #0F192B;
            border: 1px solid var(--border-subtle);
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            border-bottom: 1px solid var(--border-subtle);
        }

        .stTabs [data-baseweb="tab"] {
            color: var(--text-secondary);
            font-weight: 600;
            font-size: 0.86rem;
            padding: 8px 14px;
            border-radius: 6px 6px 0 0;
        }

        .stTabs [aria-selected="true"] {
            color: var(--accent-cyan) !important;
            background-color: rgba(14, 165, 233, 0.08);
            border-bottom-color: var(--accent-cyan) !important;
        }

        [data-testid="stExpander"] {
            background-color: #0D1626;
            border: 1px solid var(--border-subtle);
            border-radius: 9px;
        }

        [data-testid="stAlert"] {
            border-radius: 8px;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid var(--border-subtle);
            border-radius: 8px;
        }

        hr {
            border-color: var(--border-subtle);
            margin: 1rem 0;
        }

        /* =========================================
           SIDEBAR STUDY PIPELINE CARD
        ========================================= */

        .sidebar-brand {
            padding: 10px 10px 14px 10px;
            border-bottom: 1px solid var(--border-subtle);
            margin-bottom: 14px;
        }

        .sidebar-brand-row {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .sidebar-brand-name {
            color: #F8FAFC;
            font-size: 1.15rem;
            font-weight: 700;
            letter-spacing: 0.03em;
            line-height: 1.1;
        }

        .sidebar-brand-tag {
            color: var(--accent-cyan);
            font-size: 0.68rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-top: 2px;
        }

        .sidebar-study-card {
            background: #0E1829;
            border: 1px solid var(--border-subtle);
            border-radius: 8px;
            padding: 10px 12px;
            margin-top: 10px;
            margin-bottom: 10px;
            font-size: 0.78rem;
        }

        .sidebar-study-title {
            font-size: 0.68rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--text-muted);
            margin-bottom: 8px;
        }

        .sidebar-study-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 4px 0;
            color: #CBD5E1;
        }

        .sidebar-badge-ok {
            color: #2DD4BF;
            font-weight: 600;
            font-size: 0.72rem;
        }

        .sidebar-badge-pending {
            color: #64748B;
            font-weight: 500;
            font-size: 0.72rem;
        }

        /* =========================================
           FOOTER & SCROLLBAR
        ========================================= */

        .pas-footer {
            color: var(--text-muted);
            font-size: 0.75rem;
            text-align: center;
            padding: 16px 12px 6px 12px;
            margin-top: 26px;
            border-top: 1px solid var(--border-subtle);
            letter-spacing: 0.02em;
        }

        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }

        ::-webkit-scrollbar-thumb {
            background: #283C5C;
            border-radius: 8px;
        }

        ::-webkit-scrollbar-track {
            background: var(--bg-canvas);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# WORKSTATION TOP BAR & SIDEBAR CHROME
# ============================================================

_EMBLEM_SVG = (
    '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" '
    'xmlns="http://www.w3.org/2000/svg">'
    '<rect x="3" y="3" width="18" height="18" rx="4" stroke="#38BDF8" stroke-width="1.6"/>'
    '<path d="M12 7V17M7 12H17" stroke="#2DD4BF" stroke-width="2" stroke-linecap="round"/>'
    '</svg>'
)

_EMBLEM_SVG_SM = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
    'xmlns="http://www.w3.org/2000/svg">'
    '<rect x="3" y="3" width="18" height="18" rx="4" stroke="#38BDF8" stroke-width="1.6"/>'
    '<path d="M12 7V17M7 12H17" stroke="#2DD4BF" stroke-width="2" stroke-linecap="round"/>'
    '</svg>'
)


def render_app_header():
    """Render the clinical workstation top bar with live study readiness."""
    has_vol = st.session_state.get("vol") is not None
    has_mask = st.session_state.get("mask") is not None
    has_mesh = st.session_state.get("mesh") is not None

    def _pill(label, ready):
        pill_cls = "pas-pill pas-pill-ready" if ready else "pas-pill"
        dot_cls = "pas-dot pas-dot-ready" if ready else "pas-dot"
        state_txt = "Loaded" if ready else "Pending"
        return (
            f'<span class="{pill_cls}">'
            f'<span class="{dot_cls}"></span>'
            f'{html.escape(label)}: {state_txt}'
            f'</span>'
        )

    topbar_html = (
        f'<div class="pas-topbar">'
        f'<div class="pas-brand-group">'
        f'<div class="pas-emblem">{_EMBLEM_SVG}</div>'
        f'<div>'
        f'<div class="pas-brand-eyebrow">Clinical Imaging &amp; 3D Reconstruction Platform</div>'
        f'<div class="pas-brand-title">PAS-3D</div>'
        f'<div class="pas-brand-sub">'
        f'Placenta Accreta Spectrum · Clinical MRI Visualization &amp; 3D Surface Workstation'
        f'</div>'
        f'</div>'
        f'</div>'
        f'<div class="pas-status-strip">'
        f'{_pill("MRI", has_vol)}'
        f'{_pill("Mask", has_mask)}'
        f'{_pill("3D Mesh", has_mesh)}'
        f'<span class="pas-pill pas-pill-research">Research Prototype</span>'
        f'</div>'
        f'</div>'
    )
    st.markdown(topbar_html, unsafe_allow_html=True)


def render_sidebar_brand():
    """Render the clinical sidebar brand header."""
    sidebar_html = (
        f'<div class="sidebar-brand">'
        f'<div class="sidebar-brand-row">'
        f'<div class="pas-emblem" style="width:36px;height:36px;">{_EMBLEM_SVG_SM}</div>'
        f'<div>'
        f'<div class="sidebar-brand-name">PAS-3D</div>'
        f'<div class="sidebar-brand-tag">PACS 3D Workstation</div>'
        f'</div>'
        f'</div>'
        f'</div>'
    )
    st.sidebar.markdown(sidebar_html, unsafe_allow_html=True)


def render_sidebar_study_status():
    """Render a compact pipeline readiness summary in the sidebar."""
    vol = st.session_state.get("vol")
    mask = st.session_state.get("mask")
    mesh = st.session_state.get("mesh")

    vol_txt = f"{vol.shape[2]}×{vol.shape[1]}×{vol.shape[0]}" if vol is not None else "Pending"
    mask_txt = "Loaded" if mask is not None else "Pending"
    mesh_txt = f"{len(mesh.faces):,} faces" if mesh is not None else "Pending"

    vol_cls = "sidebar-badge-ok" if vol is not None else "sidebar-badge-pending"
    mask_cls = "sidebar-badge-ok" if mask is not None else "sidebar-badge-pending"
    mesh_cls = "sidebar-badge-ok" if mesh is not None else "sidebar-badge-pending"

    card_html = (
        f'<div class="sidebar-study-card">'
        f'<div class="sidebar-study-title">Active Study Pipeline</div>'
        f'<div class="sidebar-study-row"><span>1. MRI Volume</span><span class="{vol_cls}">{vol_txt}</span></div>'
        f'<div class="sidebar-study-row"><span>2. Segmentation</span><span class="{mask_cls}">{mask_txt}</span></div>'
        f'<div class="sidebar-study-row"><span>3. 3D Surface</span><span class="{mesh_cls}">{mesh_txt}</span></div>'
        f'</div>'
    )
    st.sidebar.markdown(card_html, unsafe_allow_html=True)


# ============================================================
# COMMON PAGE & SECTION HEADERS
# ============================================================

def page_header(title, subtitle=None, eyebrow="Clinical Module", badge=None):
    """Display a clinical module header across pages."""
    badge_html = (
        f'<span class="pas-page-badge">{html.escape(badge)}</span>'
        if badge
        else ""
    )
    subtitle_html = (
        f'<div class="pas-page-subtitle">{html.escape(subtitle)}</div>'
        if subtitle
        else ""
    )
    eyebrow_html = (
        f'<div class="pas-page-eyebrow">{html.escape(eyebrow)}</div>'
        if eyebrow
        else ""
    )

    header_html = (
        f'<div class="pas-page-header">'
        f'<div>{eyebrow_html}<div class="pas-page-title">{html.escape(title)}</div>{subtitle_html}</div>'
        f'{badge_html}'
        f'</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)


def section_header(title, subtitle=None):
    """Display a standardized medical section heading."""
    sub_html = (
        f'<div class="pas-section-sub">{html.escape(subtitle)}</div>'
        if subtitle
        else ""
    )
    section_html = (
        f'<div class="pas-section-header">'
        f'<div><div class="pas-section-title">{html.escape(title)}</div>{sub_html}</div>'
        f'</div>'
    )
    st.markdown(section_html, unsafe_allow_html=True)


# ============================================================
# COMMON METRIC CARD
# ============================================================

def metric_card(title, value, description=None):
    """Display a standard metric card."""
    st.metric(
        label=title,
        value=value,
        help=description,
    )


# ============================================================
# MESH VOLUME ESTIMATION HELPER (UI DISPLAY)
# ============================================================

def compute_mesh_volume_ml(mesh, fallback_ml=None):
    """
    Compute mesh volume in mL for display, falling back to signed mesh
    volume or voxel-based volume when decimation leaves micro-gaps.
    Returns (volume_ml, is_watertight_exact).
    """
    if mesh is None or getattr(mesh, "is_empty", True):
        return None, False

    if bool(getattr(mesh, "is_watertight", False)):
        try:
            vol = abs(float(mesh.volume)) / 1000.0
            if vol > 0 and vol == vol:  # finite & positive
                return vol, True
        except Exception:
            pass

    try:
        raw_vol = abs(float(mesh.volume)) / 1000.0
        if raw_vol > 0 and raw_vol == raw_vol:
            return raw_vol, False
    except Exception:
        pass

    if fallback_ml is not None:
        try:
            fb = float(fallback_ml)
            if fb > 0 and fb == fb:
                return fb, False
        except Exception:
            pass

    return None, False


# ============================================================
# APPLICATION FOOTER
# ============================================================

def show_footer():
    """Display the common PAS-3D clinical research disclaimer footer."""
    footer_html = (
        '<div class="pas-footer">'
        'PAS-3D · Placenta Accreta Spectrum MRI Visualization &amp; 3D Reconstruction'
        ' &nbsp;|&nbsp; '
        'Academic Research Prototype — Not validated for clinical diagnosis or treatment decisions.'
        '</div>'
    )
    st.markdown(footer_html, unsafe_allow_html=True)
