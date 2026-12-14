
import streamlit as st


# ============================================================
# PAS-3D DARK MEDICAL THEME
# ============================================================

def apply_theme():
    """
    Apply a common dark navy blue and black theme
    throughout the PAS-3D application.
    """

    st.set_page_config(
        page_title="PAS-3D | MRI Analysis",
        page_icon="🧬",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.markdown(
        """
        <style>

        /* =========================================
           MAIN APPLICATION
        ========================================= */

        .stApp {
            background-color: #080E1B;
            color: #E5ECF6;
        }

        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 100%;
        }

        /* =========================================
           HEADINGS AND TEXT
        ========================================= */

        h1, h2, h3, h4 {
            color: #F1F5FF !important;
            font-weight: 700;
        }

        p, label, span {
            color: inherit;
        }

        [data-testid="stCaptionContainer"] {
            color: #9BAEC8;
        }

        /* =========================================
           SIDEBAR
        ========================================= */

        [data-testid="stSidebar"] {
            background-color: #0C1527;
            border-right: 1px solid #1E3354;
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #F1F5FF !important;
        }

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label {
            color: #B8C7DC;
        }

        /* =========================================
           BUTTONS
        ========================================= */

        .stButton > button {
            background-color: #1769D2;
            color: #FFFFFF;
            border: 1px solid #287CE5;
            border-radius: 8px;
            padding: 0.55rem 1.2rem;
            font-weight: 600;
            transition: 0.2s ease;
        }

        .stButton > button:hover {
            background-color: #0E56B5;
            color: #FFFFFF;
            border: 1px solid #4B9AFF;
        }

        .stButton > button:focus {
            box-shadow: 0 0 0 2px #60A5FA;
        }

        /* =========================================
           METRIC CARDS
        ========================================= */

        [data-testid="stMetric"] {
            background-color: #111D32;
            border: 1px solid #263D5F;
            padding: 16px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
        }

        [data-testid="stMetricLabel"] {
            color: #9BAEC8 !important;
        }

        [data-testid="stMetricValue"] {
            color: #60A5FA !important;
        }

        /* =========================================
           COMMON CARDS AND PANELS
        ========================================= */

        .pas-card {
            background-color: #111D32;
            border: 1px solid #263D5F;
            border-radius: 12px;
            padding: 16px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        }

        .pas-subtitle {
            color: #9BAEC8;
            font-size: 14px;
            margin-top: -8px;
        }

        /* =========================================
           FILE UPLOADER
        ========================================= */

        [data-testid="stFileUploader"] {
            background-color: #111D32;
            border: 1px dashed #3975B8;
            border-radius: 10px;
            padding: 12px;
        }

        [data-testid="stFileUploader"] section {
            background-color: #111D32;
        }

        [data-testid="stFileUploader"] button {
            background-color: #1769D2;
            color: white;
        }

        /* =========================================
           DATAFRAMES
        ========================================= */

        [data-testid="stDataFrame"] {
            border: 1px solid #263D5F;
            border-radius: 8px;
        }

        /* =========================================
           INPUT FIELDS
        ========================================= */

        .stTextInput input,
        .stNumberInput input,
        .stTextArea textarea {
            background-color: #111D32 !important;
            color: #F1F5FF !important;
            border-radius: 7px;
            border: 1px solid #344B6D !important;
        }

        .stSelectbox div[data-baseweb="select"] {
            background-color: #111D32;
            border-radius: 7px;
        }

        [data-baseweb="popover"],
        [data-baseweb="menu"] {
            background-color: #111D32;
        }

        /* =========================================
           RADIO BUTTONS AND CHECKBOXES
        ========================================= */

        [data-testid="stRadio"] label,
        [data-testid="stCheckbox"] label {
            color: #D5E2F3 !important;
        }

        /* =========================================
           TABS
        ========================================= */

        .stTabs [data-baseweb="tab"] {
            color: #AFC2DD;
            font-weight: 600;
        }

        .stTabs [aria-selected="true"] {
            color: #60A5FA !important;
            border-bottom-color: #3B82F6 !important;
        }

        /* =========================================
           ALERT MESSAGES
        ========================================= */

        [data-testid="stAlert"] {
            border-radius: 8px;
        }

        /* =========================================
           IMAGE AND PLOTLY CONTAINERS
        ========================================= */

        [data-testid="stImage"],
        [data-testid="stPlotlyChart"] {
            border-radius: 10px;
            overflow: hidden;
        }

        /* =========================================
           DIVIDERS
        ========================================= */

        hr {
            border-color: #263D5F;
        }

        /* =========================================
           FOOTER
        ========================================= */

        .pas-footer {
            color: #8298B5;
            font-size: 12px;
            text-align: center;
            padding: 18px;
            margin-top: 20px;
            border-top: 1px solid #263D5F;
        }

        /* =========================================
           DASHBOARD HEADER
        ========================================= */

        .workstation-title {
            color: #60A5FA !important;
            font-size: 27px;
            font-weight: 700;
            margin-bottom: 5px;
        }

        .workstation-subtitle {
            color: #9BAEC8;
            font-size: 14px;
            margin-bottom: 18px;
        }

        /* =========================================
           MRI VIEWING AREA
           Keep MRI panels dark for image visibility.
        ========================================= */

        .mri-panel {
            background-color: #050914;
            border: 1px solid #263D5F;
            border-radius: 10px;
            padding: 10px;
        }

        .mri-panel-title {
            color: #FFFFFF;
            font-size: 14px;
            font-weight: 600;
        }

        /* =========================================
           SCROLLBAR
        ========================================= */

        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }

        ::-webkit-scrollbar-thumb {
            background: #344B6D;
            border-radius: 8px;
        }

        ::-webkit-scrollbar-track {
            background: #080E1B;
        }

        /* =========================================
           EXPANDERS
        ========================================= */

        [data-testid="stExpander"] {
            background-color: #111D32;
            border: 1px solid #263D5F;
            border-radius: 9px;
        }

        /* =========================================
           SELECT SLIDER
        ========================================= */

        [data-testid="stSlider"] {
            color: #60A5FA;
        }

        /* =========================================
           GENERAL CONTAINERS
        ========================================= */

        [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: #263D5F;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# COMMON PAGE HEADER
# ============================================================

def page_header(title, subtitle=None):
    """
    Display a common heading for every page.
    """

    st.title(title)

    if subtitle:
        st.caption(subtitle)

    st.divider()


# ============================================================
# COMMON METRIC CARD
# ============================================================

def metric_card(title, value, description=None):
    """
    Display a standard metric card.
    """

    st.metric(
        label=title,
        value=value,
        help=description
    )


# ============================================================
# APPLICATION FOOTER
# ============================================================

def show_footer():
    """
    Display the common PAS-3D application footer.
    """

    st.markdown(
        """
        <div class="pas-footer">
            PAS-3D | MRI Visualization and 3D Reconstruction
            <br>
            Research prototype — Not intended for clinical diagnosis.
        </div>
        """,
        unsafe_allow_html=True
    )
