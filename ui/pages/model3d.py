import streamlit as st
import numpy as np
import plotly.graph_objects as go

from core.reconstruction import reconstruct_mesh
from core.mesh_tools import (
    validate_mesh,
    smooth_mesh,
    decimate_mesh,
    reduce_noise,
    process_mesh,
)
from ui.theme import page_header, section_header, compute_mesh_volume_ml


# ============================================================
# 3D MESH VIEWER
# ============================================================

def show_3d_mesh(mesh):
    vertices = np.asarray(mesh.vertices)
    faces = np.asarray(mesh.faces)

    if len(vertices) == 0 or len(faces) == 0:
        st.error("The reconstructed mesh is empty.")
        return

    st.markdown(
        '<div class="pacs-viewport-header pacs-3d">'
        '<span>3D PLACENTAL SURFACE RECONSTRUCTION</span>'
        f'<span class="pacs-slice-badge">{len(faces):,} Faces</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    fig = go.Figure(
        data=[
            go.Mesh3d(
                x=vertices[:, 0],
                y=vertices[:, 1],
                z=vertices[:, 2],
                i=faces[:, 0],
                j=faces[:, 1],
                k=faces[:, 2],
                color="#0EA5E9",
                opacity=1.0,
                flatshading=False,
                lighting=dict(
                    ambient=0.5,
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
        ),
        paper_bgcolor="#04070D",
        plot_bgcolor="#04070D",
        font=dict(color="#E2E8F0"),
        height=580,
        margin=dict(l=0, r=0, t=12, b=0),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": True, "scrollZoom": True, "displaylogo": False},
    )

    st.markdown(
        '<div class="pacs-viewport-footer">'
        '<span>Coordinate System: Physical LPS (mm)</span>'
        '<span>Controls: Left-Drag Rotate · Scroll Zoom · Right-Drag Pan</span>'
        '</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# RECONSTRUCTION DIAGNOSTICS
# ============================================================

def show_reconstruction_diagnostics(vol, mask, spacing, affine, mesh):
    section_header(
        "Coordinate & Geometry Diagnostics",
        "Physical LPS affine transform and bounding-box verification",
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("MRI Shape (ZYX)", str(vol.shape))
    c2.metric("Mask Shape (ZYX)", str(mask.shape))
    c3.metric("Mesh Volume (mm³)", f"{mesh.volume:,.2f}")

    st.markdown(
        (
            f'<table class="pas-kv-table" style="margin-top:8px;">'
            f'<tr><td class="pas-kv-label">Voxel Spacing (ZYX mm)</td><td class="pas-kv-val">{spacing}</td></tr>'
            f'<tr><td class="pas-kv-label">Mesh Extents (X, Y, Z mm)</td><td class="pas-kv-val">{np.array2string(np.asarray(mesh.extents), precision=2)}</td></tr>'
            f'<tr><td class="pas-kv-label">Mesh Centroid (mm)</td><td class="pas-kv-val">{np.array2string(np.asarray(mesh.centroid), precision=2)}</td></tr>'
            f'<tr><td class="pas-kv-label">Mesh Bounds (min / max mm)</td><td class="pas-kv-val">{np.array2string(np.asarray(mesh.bounds), precision=2)}</td></tr>'
            f'</table>'
        ),
        unsafe_allow_html=True,
    )

    if affine is not None:
        st.caption("Physical Affine Matrix (LPS):")
        st.code(np.array2string(np.asarray(affine), precision=4))

    extents = np.asarray(mesh.extents)
    if np.any(extents <= 0):
        st.warning("One or more mesh dimensions are zero or invalid.")

    st.caption(
        "These measurements verify physical dimensions and coordinate transformations."
    )


# ============================================================
# MAIN PAGE
# ============================================================

def render():
    page_header(
        "3D Surface Reconstruction & Mesh Processing",
        "Generate, analyze, smooth, and optimize the 3D placental surface model from segmentation masks.",
        eyebrow="3D Volumetric Modeling",
        badge="Marching Cubes",
    )

    vol = st.session_state.get("vol")
    mask = st.session_state.get("mask")
    spacing = st.session_state.get("spacing")
    affine = st.session_state.get("affine")

    if vol is None:
        st.warning("Please upload and load an MRI volume first.")
        return

    if spacing is None:
        st.error("Voxel spacing is missing. Reload the MRI volume.")
        return

    if len(spacing) != 3:
        st.error("Invalid voxel spacing. Expected three values.")
        return

    if mask is None:
        st.warning(
            "No segmentation mask is available. "
            "Upload a matching segmentation mask in MRI Upload first."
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

    voxel_volume = float(np.prod(spacing))
    segmented_volume_ml = foreground_voxels * voxel_volume / 1000

    with st.container(border=True):
        section_header(
            "Segmentation Readiness & 3D Generation",
            "Convert the verified binary segmentation mask into an anatomically scaled 3D surface mesh",
        )
        col1, col2, col3 = st.columns(3)
        col1.metric("Foreground Voxels", f"{foreground_voxels:,}")
        col2.metric("Segmented Volume", f"{segmented_volume_ml:.2f} mL")
        col3.metric(
            "Voxel Spacing (ZYX)",
            f"{spacing[0]:.2f} × {spacing[1]:.2f} × {spacing[2]:.2f} mm",
        )

        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

        if st.button(
            "Generate 3D Reconstruction",
            type="primary",
            use_container_width=True,
        ):
            try:
                with st.spinner("Generating 3D model..."):
                    mesh = reconstruct_mesh(
                        mask,
                        spacing,
                        affine=affine,
                        array_order="ZYX",
                    )

                    if mesh is None or mesh.is_empty:
                        st.error("Unable to generate a 3D model.")
                        return

                    st.session_state["mesh"] = mesh
                    st.session_state["original_mesh"] = mesh.copy()
                    st.session_state["mesh_spacing"] = tuple(spacing)
                    st.session_state["_m3d_gen_ok"] = True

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

                st.rerun()

            except Exception as error:
                st.error(f"3D reconstruction failed: {error}")

        if st.session_state.pop("_m3d_gen_ok", False):
            st.success("3D reconstruction generated successfully!")

    mesh = st.session_state.get("mesh")

    if mesh is None:
        st.info("Click Generate 3D Reconstruction above to create your 3D model.")
        return

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    show_3d_mesh(mesh)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    with st.expander("View Coordinate & Reconstruction Diagnostics"):
        show_reconstruction_diagnostics(vol, mask, spacing, affine, mesh)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    section_header(
        "Quantitative Mesh Analysis",
        "Real-time surface and volumetric metrics of the active 3D mesh",
    )

    info = validate_mesh(mesh)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Vertices", f"{info['vertices']:,}")
    c2.metric("Faces", f"{info['faces']:,}")
    vol_ml, vol_exact = (
        (info["volume_ml"], True)
        if info["volume_ml"] is not None
        else compute_mesh_volume_ml(mesh, fallback_ml=segmented_volume_ml)
    )
    c3.metric(
        "Mesh Volume",
        f"{vol_ml:.2f} mL" if vol_ml is not None else "Unavailable",
        help=(
            None
            if vol_exact or vol_ml is None
            else "Estimated from surface mesh (mesh is not strictly watertight after optimization)."
        ),
    )
    c4.metric("Surface Area", f"{info['surface_area_mm2']:.2f} mm²")
    c5.metric("Watertight", "Yes" if info["watertight"] else "No")

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        section_header(
            "Mesh Post-Processing & Optimization",
            "Refine surface smoothness, triangle density, and topological noise",
        )

        tab1, tab2, tab3 = st.tabs(
            [
                "Smooth Mesh",
                "Decimate Mesh",
                "Reduce Noise and Optimise",
            ]
        )

        with tab1:
            st.caption("Apply Laplacian/Taubin smoothing to reduce voxel stair-stepping artifacts.")
            iterations = st.slider(
                "Smoothing iterations",
                1,
                50,
                10,
                key="smooth_iterations",
            )
            if st.button("Apply Smoothing", key="apply_smoothing", type="primary"):
                try:
                    st.session_state["mesh"] = smooth_mesh(
                        mesh.copy(),
                        iterations=iterations,
                    )
                    st.session_state["_m3d_opt_msg"] = "Smoothing completed!"
                    st.rerun()
                except Exception as error:
                    st.error(f"Smoothing failed: {error}")

        with tab2:
            st.caption("Reduce polygon face count while preserving anatomical contours.")
            reduction = st.slider(
                "Face reduction ratio",
                0.1,
                0.9,
                0.3,
                step=0.1,
                key="decimation_reduction",
            )
            if st.button("Apply Decimation", key="apply_decimation", type="primary"):
                try:
                    st.session_state["mesh"] = decimate_mesh(
                        mesh.copy(),
                        reduction=reduction,
                    )
                    st.session_state["_m3d_opt_msg"] = "Decimation completed!"
                    st.rerun()
                except Exception as error:
                    st.error(f"Decimation failed: {error}")

        with tab3:
            st.caption("Filter disconnected small islands and apply combined smoothing & decimation.")
            smoothing = st.slider(
                "Smoothing iterations",
                0,
                30,
                5,
                key="process_smoothing",
            )
            reduction = st.slider(
                "Face reduction ratio",
                0.1,
                0.9,
                0.3,
                step=0.1,
                key="process_reduction",
            )
            min_faces = st.number_input(
                "Minimum component faces",
                min_value=1,
                max_value=1000,
                value=10,
            )
            if st.button(
                "Reduce Noise and Optimise",
                key="reduce_noise_optimise",
                type="primary",
                use_container_width=True,
            ):
                try:
                    st.session_state["mesh"] = process_mesh(
                        mesh.copy(),
                        smoothing_iterations=smoothing,
                        reduction=reduction,
                        min_component_faces=int(min_faces),
                    )
                    st.session_state["_m3d_opt_msg"] = "Mesh optimization completed!"
                    st.rerun()
                except Exception as error:
                    st.error(f"Optimization failed: {error}")

        opt_msg = st.session_state.pop("_m3d_opt_msg", None)
        if opt_msg:
            st.success(opt_msg)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        r_col1, r_col2 = st.columns([3, 1], vertical_alignment="center")
        with r_col1:
            section_header(
                "Revert to Baseline Reconstruction",
                "Discard post-processing edits and restore the initial marching-cubes mesh",
            )
        with r_col2:
            if st.button("Restore Original 3D Model", use_container_width=True):
                original = st.session_state.get("original_mesh")
                if original is not None:
                    st.session_state["mesh"] = original.copy()
                    st.session_state["_m3d_reset_ok"] = True
                    st.rerun()
                else:
                    st.warning("Original model is not available.")

        if st.session_state.pop("_m3d_reset_ok", False):
            st.success("Original model restored.")
