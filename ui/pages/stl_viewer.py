import streamlit as st
import trimesh
import plotly.graph_objects as go
import numpy as np

from ui.theme import page_header, section_header, compute_mesh_volume_ml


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
                color="#38BDF8",
                opacity=1.0,
                flatshading=False,
                lighting=dict(
                    ambient=0.55,
                    diffuse=0.8,
                    specular=0.45,
                    roughness=0.45,
                ),
            )
        ]
    )

    fig.update_layout(
        scene=dict(
            xaxis_title="X (mm)",
            yaxis_title="Y (mm)",
            zaxis_title="Z (mm)",
            aspectmode="data",
            bgcolor="#04070D",
            xaxis=dict(
                backgroundcolor="#04070D",
                gridcolor="#1D2C44",
                color="#94A3B8",
            ),
            yaxis=dict(
                backgroundcolor="#04070D",
                gridcolor="#1D2C44",
                color="#94A3B8",
            ),
            zaxis=dict(
                backgroundcolor="#04070D",
                gridcolor="#1D2C44",
                color="#94A3B8",
            ),
            camera=dict(
                projection=dict(type="perspective"),
            ),
        ),
        paper_bgcolor="#04070D",
        plot_bgcolor="#04070D",
        font=dict(color="#E2E8F0"),
        height=620,
        margin=dict(l=0, r=0, t=12, b=0),
    )

    return fig


# ============================================================
# MAIN STL VIEWER PAGE
# ============================================================

def render():
    page_header(
        "Standalone STL Surface Inspector",
        "Load and inspect previously exported anatomical STL models directly inside the workstation.",
        eyebrow="Surface Verification",
        badge="STL Viewer",
    )

    with st.container(border=True):
        section_header(
            "Load STL Surface File",
            "Upload an exported .stl mesh to inspect geometry and volumetric integrity",
        )
        uploaded_file = st.file_uploader(
            "Choose STL file",
            type=["stl"],
            key="stl_viewer_upload",
        )

    if uploaded_file is None:
        st.info("Upload an STL file above to inspect your 3D model.")
        return

    try:
        mesh = trimesh.load(
            file_obj=uploaded_file,
            file_type="stl",
            force="mesh",
            process=True,
        )

        if mesh.is_empty or len(mesh.faces) == 0:
            st.error("The STL file does not contain a valid surface.")
            return

        st.success(f"Loaded `{uploaded_file.name}` successfully.")

        section_header(
            "STL Model Measurements",
            "Topological and physical surface metrics",
        )

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Vertices", f"{len(mesh.vertices):,}")
        col2.metric("Faces", f"{len(mesh.faces):,}")
        col3.metric("Surface Area", f"{mesh.area:,.2f} mm²")
        vol_ml, vol_exact = compute_mesh_volume_ml(mesh)
        col4.metric(
            "Volume",
            f"{vol_ml:.2f} mL" if vol_ml is not None else "Unavailable",
            help=(
                None
                if vol_exact or vol_ml is None
                else "Estimated from surface mesh (exported STL is not strictly watertight)."
            ),
        )

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        st.markdown(
            '<div class="pacs-viewport-header pacs-3d">'
            '<span>INTERACTIVE STL VIEWPORT</span>'
            f'<span class="pacs-slice-badge">{len(mesh.faces):,} Faces</span>'
            '</div>',
            unsafe_allow_html=True,
        )

        fig = create_3d_figure(mesh)

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "scrollZoom": True,
                "displaylogo": False,
                "responsive": True,
            },
            key="uploaded_stl_3d_view",
        )

        st.markdown(
            '<div class="pacs-viewport-footer">'
            '<span>Units: Millimeters (mm)</span>'
            '<span>Left-Drag: Rotate · Scroll: Zoom · Right-Drag: Pan</span>'
            '</div>',
            unsafe_allow_html=True,
        )

    except Exception as error:
        st.error(f"Unable to display STL model: {error}")
