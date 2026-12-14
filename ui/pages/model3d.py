
import streamlit as st
import numpy as np
import plotly.graph_objects as go

from core.reconstruction import reconstruct_mesh
from core.mesh_tools import (
    validate_mesh,
    smooth_mesh,
    decimate_mesh,
    reduce_noise,
    process_mesh
)


# ============================================================
# PAS-3D FRONTEND THEME
# ============================================================

def model3d_page_style():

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
        margin-bottom: 5px;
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
        font-weight: 600;
        min-height: 42px;
    }

    .stButton > button:hover {
        background: linear-gradient(90deg, #2385CC, #43A5F5);
        color: white;
        border: none;
    }

    div[data-testid="stTabs"] button {
        color: #B8CCE8;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #60A5FA;
    }

    div[data-testid="stAlert"] {
        border-radius: 10px;
    }

    hr {
        border-color: #263B59;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================
# 3D MESH VIEWER
# ============================================================

def show_3d_mesh(mesh):

    vertices = np.asarray(mesh.vertices)
    faces = np.asarray(mesh.faces)

    if len(vertices) == 0 or len(faces) == 0:
        st.error("The reconstructed mesh is empty.")
        return

    fig = go.Figure(
        data=[
            go.Mesh3d(
                x=vertices[:, 0],
                y=vertices[:, 1],
                z=vertices[:, 2],
                i=faces[:, 0],
                j=faces[:, 1],
                k=faces[:, 2],
                color="#2878B5",
                opacity=1,
                flatshading=False,
                lighting=dict(
                    ambient=0.5,
                    diffuse=0.8,
                    specular=0.5,
                    roughness=0.5
                )
            )
        ]
    )

    fig.update_layout(
        title=dict(
            text="3D Reconstructed Model",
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
            )
        ),
        paper_bgcolor="#0B1425",
        plot_bgcolor="#0B1425",
        font=dict(color="#DCE9FA"),
        height=600,
        margin=dict(l=0, r=0, t=50, b=0)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# RECONSTRUCTION DIAGNOSTICS
# ============================================================

def show_reconstruction_diagnostics(vol, mask, spacing, affine, mesh):

    st.markdown(
        '<div class="section-title">Reconstruction Diagnostics</div>',
        unsafe_allow_html=True
    )

    st.write("MRI shape:", vol.shape)
    st.write("Mask shape:", mask.shape)
    st.write("Voxel spacing (ZYX):", spacing)

    if affine is not None:
        st.write("Physical affine matrix (LPS):")
        st.code(np.array2string(
            np.asarray(affine),
            precision=4
        ))

    st.write("Mesh bounds:")
    st.write(np.asarray(mesh.bounds))

    st.write("Mesh extents (X, Y, Z):")
    st.write(np.asarray(mesh.extents))

    st.write("Mesh centroid:")
    st.write(np.asarray(mesh.centroid))

    st.write("Mesh volume (mm³):", mesh.volume)

    extents = np.asarray(mesh.extents)

    if np.any(extents <= 0):
        st.warning("One or more mesh dimensions are zero or invalid.")

    st.caption(
        "These measurements help identify unexpected physical "
        "dimensions and coordinate transformations."
    )


# ============================================================
# MAIN PAGE
# ============================================================

def render():

    model3d_page_style()

    st.markdown(
        '<div class="pas-title">PAS-3D | 3D Reconstruction</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="pas-subtitle">'
        'Generate, visualize, analyse and optimize the 3D '
        'placental segmentation model.'
        '</div>',
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # LOAD SESSION DATA
    # --------------------------------------------------------

    vol = st.session_state.get("vol")
    mask = st.session_state.get("mask")
    spacing = st.session_state.get("spacing")
    affine = st.session_state.get("affine")

    # --------------------------------------------------------
    # CHECK MRI AVAILABILITY
    # --------------------------------------------------------

    if vol is None:
        st.warning("Please upload and load an MRI volume first.")
        return

    if spacing is None:
        st.error("Voxel spacing is missing. Reload the MRI volume.")
        return

    if len(spacing) != 3:
        st.error("Invalid voxel spacing. Expected three values.")
        return

    # --------------------------------------------------------
    # CHECK SEGMENTATION MASK
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Segmentation Information</div>',
        unsafe_allow_html=True
    )

    if mask is None:
        st.warning(
            "No segmentation mask is available. "
            "Complete AI segmentation or load a matching mask first."
        )
        return

    mask = np.asarray(mask)

    if mask.ndim != 3:
        st.error("Segmentation mask must be a 3D array.")
        return

    if mask.shape != vol.shape:
        st.error(
            f"Segmentation mask dimensions {mask.shape} "
            f"do not match MRI dimensions {vol.shape}."
        )
        return

    foreground_voxels = int(np.count_nonzero(mask))

    if foreground_voxels == 0:
        st.error("The segmentation mask contains no foreground voxels.")
        return

    # --------------------------------------------------------
    # SEGMENTED VOLUME
    # --------------------------------------------------------

    voxel_volume = float(np.prod(spacing))

    segmented_volume_ml = (
        foreground_voxels * voxel_volume / 1000
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Foreground Voxels",
            f"{foreground_voxels:,}"
        )

    with col2:
        st.metric(
            "Segmented Volume",
            f"{segmented_volume_ml:.2f} mL"
        )

    st.divider()

    # --------------------------------------------------------
    # GENERATE 3D MESH
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Generate 3D Model</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Convert the available segmentation mask into an "
        "interactive 3D reconstructed model."
    )

    if st.button(
        "Generate 3D Reconstruction",
        type="primary",
        use_container_width=True
    ):

        try:

            with st.spinner("Generating 3D model..."):

                mesh = reconstruct_mesh(
                    mask,
                    spacing,
                    affine=affine,
                    array_order="ZYX"
                )

                if mesh is None or mesh.is_empty:
                    st.error("Unable to generate a 3D model.")
                    return

                # Save original and working meshes
                st.session_state["mesh"] = mesh
                st.session_state["original_mesh"] = mesh.copy()

                # Save geometry information
                st.session_state["mesh_spacing"] = tuple(spacing)

            st.success("3D reconstruction generated successfully!")

            # Terminal diagnostics
            print("\n========== ACTUAL MRI MESH DEBUG ==========")
            print("MRI shape:", vol.shape)
            print("Mask shape:", mask.shape)
            print("Spacing:", spacing)
            print("Affine:")
            print(affine)
            print("Mesh bounds:")
            print(mesh.bounds)
            print("Mesh extents:")
            print(mesh.extents)
            print("Mesh centroid:")
            print(mesh.centroid)
            print("Mesh volume:", mesh.volume)
            print("===========================================\n")

        except Exception as error:

            st.error(
                f"3D reconstruction failed: {error}"
            )

    # --------------------------------------------------------
    # GET GENERATED MESH
    # --------------------------------------------------------

    mesh = st.session_state.get("mesh")

    if mesh is None:
        st.info(
            "Click Generate 3D Reconstruction to create your model."
        )
        return

    st.divider()

    # --------------------------------------------------------
    # DISPLAY 3D MODEL
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Interactive 3D Viewer</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Rotate, zoom and inspect the reconstructed model "
        "using your mouse."
    )

    show_3d_mesh(mesh)

    # --------------------------------------------------------
    # RECONSTRUCTION DIAGNOSTICS
    # --------------------------------------------------------

    with st.expander("View Reconstruction Diagnostics"):

        show_reconstruction_diagnostics(
            vol,
            mask,
            spacing,
            affine,
            mesh
        )

    # --------------------------------------------------------
    # MESH ANALYSIS
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">3D Model Analysis</div>',
        unsafe_allow_html=True
    )

    info = validate_mesh(mesh)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Vertices",
            f"{info['vertices']:,}"
        )

    with col2:
        st.metric(
            "Faces",
            f"{info['faces']:,}"
        )

    with col3:

        if info["volume_ml"] is not None:
            st.metric(
                "Mesh Volume",
                f"{info['volume_ml']:.2f} mL"
            )
        else:
            st.metric(
                "Mesh Volume",
                "Unavailable"
            )

    col4, col5 = st.columns(2)

    with col4:
        st.metric(
            "Surface Area",
            f"{info['surface_area_mm2']:.2f} mm²"
        )

    with col5:
        st.metric(
            "Watertight",
            "Yes" if info["watertight"] else "No"
        )

    st.divider()

    # --------------------------------------------------------
    # MESH OPTIMIZATION
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Mesh Optimization</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Improve the reconstructed mesh using smoothing, "
        "decimation and noise reduction."
    )

    tab1, tab2, tab3 = st.tabs(
        [
            "Smooth Mesh",
            "Decimate Mesh",
            "Reduce Noise and Optimise"
        ]
    )

    # --------------------------------------------------------
    # TAB 1: SMOOTH MESH
    # --------------------------------------------------------

    with tab1:

        st.subheader("Smooth Mesh")

        st.caption(
            "Apply smoothing to reduce surface irregularities."
        )

        iterations = st.slider(
            "Smoothing iterations",
            1,
            50,
            10,
            key="smooth_iterations"
        )

        if st.button(
            "Apply Smoothing",
            key="apply_smoothing"
        ):

            try:

                st.session_state["mesh"] = smooth_mesh(
                    mesh.copy(),
                    iterations=iterations
                )

                st.success("Smoothing completed!")

                st.rerun()

            except Exception as error:

                st.error(
                    f"Smoothing failed: {error}"
                )

    # --------------------------------------------------------
    # TAB 2: DECIMATE MESH
    # --------------------------------------------------------

    with tab2:

        st.subheader("Decimate Mesh")

        st.caption(
            "Reduce the number of mesh faces while simplifying the model."
        )

        reduction = st.slider(
            "Face reduction",
            0.1,
            0.9,
            0.3,
            step=0.1,
            key="decimation_reduction"
        )

        if st.button(
            "Apply Decimation",
            key="apply_decimation"
        ):

            try:

                st.session_state["mesh"] = decimate_mesh(
                    mesh.copy(),
                    reduction=reduction
                )

                st.success("Decimation completed!")

                st.rerun()

            except Exception as error:

                st.error(
                    f"Decimation failed: {error}"
                )

    # --------------------------------------------------------
    # TAB 3: REDUCE NOISE AND OPTIMISE
    # --------------------------------------------------------

    with tab3:

        st.subheader("Reduce Noise and Optimise")

        st.caption(
            "Apply combined mesh processing using the selected parameters."
        )

        smoothing = st.slider(
            "Smoothing iterations",
            0,
            30,
            5,
            key="process_smoothing"
        )

        reduction = st.slider(
            "Face reduction",
            0.1,
            0.9,
            0.3,
            step=0.1,
            key="process_reduction"
        )

        min_faces = st.number_input(
            "Minimum component faces",
            min_value=1,
            max_value=1000,
            value=10
        )

        if st.button(
            "Reduce Noise and Optimise",
            key="reduce_noise_optimise",
            use_container_width=True
        ):

            try:

                st.session_state["mesh"] = process_mesh(
                    mesh.copy(),
                    smoothing_iterations=smoothing,
                    reduction=reduction,
                    min_component_faces=int(min_faces)
                )

                st.success(
                    "Mesh optimization completed!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Optimization failed: {error}"
                )

    st.divider()

    # --------------------------------------------------------
    # RESET ORIGINAL MODEL
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Model Reset</div>',
        unsafe_allow_html=True
    )

    if st.button(
        "Restore Original 3D Model",
        use_container_width=True
    ):

        original = st.session_state.get("original_mesh")

        if original is not None:

            st.session_state["mesh"] = original.copy()

            st.success(
                "Original model restored."
            )

            st.rerun()

        else:

            st.warning(
                "Original model is not available."
            )

    st.divider()

    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    st.caption(
        "Research prototype only. This model is not intended "
        "for clinical diagnosis or treatment decisions."
    )
