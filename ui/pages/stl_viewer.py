
import streamlit as st
import trimesh
import plotly.graph_objects as go
import numpy as np


# ============================================================
# PAS-3D FRONTEND THEME
# ============================================================

def stl_viewer_page_style():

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

    .stButton > button {
        background: linear-gradient(90deg, #1769AA, #2689D8);
        color: white;
        border: none;
        border-radius: 8px;
    }

    div[data-testid="stFileUploader"] {
        background-color: #101D32;
        border: 1px dashed #3979B8;
        border-radius: 12px;
        padding: 15px;
    }

    hr {
        border-color: #263B59;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================
# INTERACTIVE STL FIGURE
# ============================================================

def create_3d_figure(mesh):

    vertices = np.asarray(mesh.vertices)
    faces = np.asarray(mesh.faces)

    fig = go.Figure(
        data=[
            go.Mesh3d(
                x=vertices[:, 0],
                y=vertices[:, 1],
                z=vertices[:, 2],
                i=faces[:, 0],
                j=faces[:, 1],
                k=faces[:, 2],
                color="#60A5FA",
                opacity=1,
                flatshading=False,
                lighting=dict(
                    ambient=0.6,
                    diffuse=0.8,
                    specular=0.5,
                    roughness=0.5
                )
            )
        ]
    )

    fig.update_layout(
        title=dict(
            text="Interactive STL Model",
            font=dict(color="#EAF2FF", size=20)
        ),
        scene=dict(
            xaxis_title="X (mm)",
            yaxis_title="Y (mm)",
            zaxis_title="Z (mm)",
            aspectmode="data",
            bgcolor="#0B1425",
            xaxis=dict(
                backgroundcolor="#0B1425",
                gridcolor="#263B59",
                color="#A9BEDB"
            ),
            yaxis=dict(
                backgroundcolor="#0B1425",
                gridcolor="#263B59",
                color="#A9BEDB"
            ),
            zaxis=dict(
                backgroundcolor="#0B1425",
                gridcolor="#263B59",
                color="#A9BEDB"
            ),
            camera=dict(
                projection=dict(type="perspective")
            )
        ),
        paper_bgcolor="#0B1425",
        plot_bgcolor="#0B1425",
        font=dict(color="#DCE9FA"),
        height=650,
        margin=dict(l=0, r=0, t=50, b=0)
    )

    return fig


# ============================================================
# MAIN STL VIEWER PAGE
# ============================================================

def render():

    stl_viewer_page_style()

    st.markdown(
        '<div class="pas-title">PAS-3D | STL Model Viewer</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="pas-subtitle">'
        'Upload and interactively inspect your previously exported '
        '3D segmentation model.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-title">Upload STL Model</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Upload your previously exported STL model "
        "to view it directly inside PAS-3D."
    )

    uploaded_file = st.file_uploader(
        "Choose STL file",
        type=["stl"],
        key="stl_viewer_upload"
    )

    if uploaded_file is None:
        st.info("Upload an STL file to view your 3D model.")
        return

    try:
        mesh = trimesh.load(
            file_obj=uploaded_file,
            file_type="stl",
            force="mesh",
            process=True
        )

        if mesh.is_empty or len(mesh.faces) == 0:
            st.error("The STL file does not contain a valid surface.")
            return

        st.success("STL model loaded successfully!")

        st.markdown(
            '<div class="section-title">STL Model Measurements</div>',
            unsafe_allow_html=True
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Vertices", f"{len(mesh.vertices):,}")

        with col2:
            st.metric("Faces", f"{len(mesh.faces):,}")

        with col3:
            st.metric("Surface Area", f"{mesh.area:.2f} mm²")

        with col4:
            if mesh.is_watertight:
                st.metric(
                    "Volume",
                    f"{abs(mesh.volume) / 1000:.2f} mL"
                )
            else:
                st.metric("Volume", "Unavailable")

        st.divider()

        st.markdown(
            '<div class="section-title">Interactive 3D Model</div>',
            unsafe_allow_html=True
        )

        st.caption(
            "Rotate, zoom and inspect your exported 3D model."
        )

        fig = create_3d_figure(mesh)

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "scrollZoom": True,
                "displaylogo": False,
                "responsive": True
            },
            key="uploaded_stl_3d_view"
        )

        st.info(
            "Left-click and drag to rotate. "
            "Scroll to zoom. Right-click and drag to pan. "
            "Use the camera reset control to restore the view."
        )

    except Exception as error:
        st.error(f"Unable to display STL model: {error}")
