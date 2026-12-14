
import streamlit as st

from core.export import (
    SUPPORTED_FORMATS,
    mesh_to_bytes,
    validate_export
)


# ============================================================
# PAS-3D FRONTEND THEME
# ============================================================

def export_page_style():

    st.markdown("""
    <style>
    .main {
        background-color: #080F1E;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .pas-title {
        font-size: 34px;
        font-weight: 800;
        color: #EAF2FF;
        margin-bottom: 6px;
    }

    .pas-subtitle {
        color: #91A7C7;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .section-title {
        color: #60A5FA;
        font-size: 21px;
        font-weight: 700;
        margin-top: 15px;
        margin-bottom: 12px;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #111E35, #0D172A);
        border: 1px solid #233B60;
        padding: 17px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #A9BEDB;
    }

    div[data-testid="stMetricValue"] {
        color: #EAF2FF;
    }

    .stButton > button,
    .stDownloadButton > button {
        background: linear-gradient(90deg, #1769AA, #2689D8);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        min-height: 42px;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: linear-gradient(90deg, #2385CC, #43A5F5);
        color: white;
        border: none;
    }

    hr {
        border-color: #263B59;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================
# MAIN EXPORT PAGE
# ============================================================

def render():

    export_page_style()

    st.markdown(
        '<div class="pas-title">PAS-3D | 3D Model Export</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="pas-subtitle">'
        'Export your reconstructed placental segmentation model '
        'into standard 3D file formats.'
        '</div>',
        unsafe_allow_html=True
    )

    # Get reconstructed mesh
    mesh = st.session_state.get("mesh")

    if mesh is None:

        st.warning(
            "No 3D model is available. Please generate "
            "a 3D reconstruction first."
        )

        st.info(
            "Go to the 3D Processing or Four-Up Dashboard "
            "page and generate the 3D model."
        )

        return

    st.divider()

    # ------------------------------------------------
    # MESH INFORMATION
    # ------------------------------------------------

    st.markdown(
        '<div class="section-title">Model Information</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Vertices",
            f"{len(mesh.vertices):,}"
        )

    with col2:
        st.metric(
            "Faces",
            f"{len(mesh.faces):,}"
        )

    with col3:
        st.metric(
            "Watertight",
            "Yes" if mesh.is_watertight else "No"
        )

    st.divider()

    # ------------------------------------------------
    # FORMAT SELECTION
    # ------------------------------------------------

    st.markdown(
        '<div class="section-title">Export Settings</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Choose the required file format and provide a name "
        "for your exported 3D model."
    )

    file_format = st.selectbox(
        "Select Export Format",
        SUPPORTED_FORMATS,
        format_func=lambda x: x.upper()
    )

    file_name = st.text_input(
        "File Name",
        value="PAS3D_Reconstruction"
    )

    st.caption(
        "Supported formats: STL, PLY and OBJ."
    )

    # ------------------------------------------------
    # EXPORT VALIDATION AND DOWNLOAD
    # ------------------------------------------------

    if st.button(
        "Prepare Export",
        use_container_width=True
    ):

        try:

            validation = validate_export(
                mesh,
                file_format
            )

            if isinstance(validation, dict):

                if not validation.get("valid", False):

                    st.error(
                        "Export validation failed. "
                        "Please check the mesh."
                    )

                    return

            elif validation is False:

                st.error("Export validation failed.")
                return

            file_data = mesh_to_bytes(
                mesh,
                file_format
            )

            if not file_data:

                st.error("Could not generate the export file.")
                return

            st.session_state["export_data"] = file_data
            st.session_state["export_format"] = file_format
            st.session_state["export_filename"] = file_name

            st.success(
                f"{file_format.upper()} file prepared successfully."
            )

        except Exception as error:

            st.error(f"Export failed: {error}")

    # ------------------------------------------------
    # DOWNLOAD
    # ------------------------------------------------

    export_data = st.session_state.get("export_data")
    export_format = st.session_state.get("export_format")
    export_filename = st.session_state.get("export_filename")

    if (
        export_data is not None
        and export_format is not None
        and export_filename
    ):

        st.divider()

        st.markdown(
            '<div class="section-title">Download Your Model</div>',
            unsafe_allow_html=True
        )

        st.write(
            "Your model has been prepared and is ready to download."
        )

        st.download_button(
            label=f"Download {export_format.upper()} File",
            data=export_data,
            file_name=f"{export_filename}.{export_format}",
            mime="application/octet-stream",
            use_container_width=True
        )

        st.success("Your 3D model is ready for download.")
