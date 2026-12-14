import streamlit as st
import numpy as np
import plotly.graph_objects as go

from PIL import Image
from core.reconstruction import reconstruct_mesh


# ============================================================
# 1. PAS-3D DARK BLUE MEDICAL DASHBOARD THEME
# ============================================================

def dashboard_style():

    st.markdown("""
    <style>
    .stApp {
        background: #080E1B;
        color: #E5ECF6;
    }

    .block-container {
        max-width: 100% !important;
        padding: 0.8rem 1rem !important;
    }

    section[data-testid="stSidebar"] {
        background: #0C1527;
        border-right: 1px solid #263D5F;
    }

    header[data-testid="stHeader"] {
        background: #080E1B;
    }

    h1, h2, h3, h4, p, label {
        color: #E5ECF6 !important;
    }

    div[data-testid="stHorizontalBlock"] {
        gap: 0.5rem;
    }

    div[data-testid="stVerticalBlock"] {
        gap: 0.35rem;
    }

    .workstation-title {
        font-size: 25px;
        font-weight: 750;
        color: #60A5FA !important;
        margin-bottom: 4px;
    }

    .workstation-subtitle {
        color: #9BAEC8 !important;
        font-size: 13px;
        margin-bottom: 12px;
    }

    .view-header {
        padding: 7px 10px;
        font-size: 12px;
        font-weight: 700;
        color: white !important;
        border-radius: 6px 6px 0 0;
        margin-top: 3px;
    }

    .axial-header {
        background: #752B39;
        border-left: 4px solid #F87171;
    }

    .coronal-header {
        background: #155E42;
        border-left: 4px solid #4ADE80;
    }

    .sagittal-header {
        background: #765B16;
        border-left: 4px solid #FACC15;
    }

    .three-d-header {
        background: #39316E;
        border-left: 4px solid #A78BFA;
    }

    .view-footer {
        padding: 6px 9px;
        font-size: 10px;
        color: #B8C7DC !important;
        background: #111D32;
        border: 1px solid #263D5F;
        border-radius: 0 0 6px 6px;
    }

    div[data-testid="stImage"] {
        background: #050914;
        border: 1px solid #263D5F;
        padding: 3px;
        border-radius: 5px;
    }

    div[data-testid="stPlotlyChart"] {
        background: #111D32;
        border: 1px solid #39316E;
        border-radius: 6px;
    }

    div.stButton > button {
        background: #1769D2;
        color: white;
        border: 1px solid #287CE5;
        border-radius: 6px;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background: #0E56B5;
        color: white;
        border: 1px solid #60A5FA;
    }

    div[data-testid="stMetric"] {
        background: #111D32;
        border: 1px solid #263D5F;
        border-radius: 8px;
        padding: 10px;
    }

    [data-testid="stMetricLabel"] {
        color: #9BAEC8 !important;
    }

    [data-testid="stMetricValue"] {
        color: #60A5FA !important;
    }

    [data-testid="stSlider"] {
        color: #60A5FA;
    }

    [data-testid="stCheckbox"] label {
        color: #D5E2F3 !important;
    }

    hr {
        border-color: #263D5F;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================
# 2. PHYSICAL MRI IMAGE RESIZING
# ============================================================

def physical_resize(
    image,
    pixel_spacing_y,
    pixel_spacing_x,
    max_dimension=520
):

    image = np.asarray(image)

    physical_height = image.shape[0] * pixel_spacing_y
    physical_width = image.shape[1] * pixel_spacing_x

    aspect = physical_width / max(physical_height, 1e-8)

    if aspect >= 1:
        new_width = max_dimension
        new_height = max(1, int(max_dimension / aspect))
    else:
        new_height = max_dimension
        new_width = max(1, int(max_dimension * aspect))

    pil_image = Image.fromarray(image)

    return pil_image.resize(
        (new_width, new_height),
        Image.Resampling.BILINEAR
    )


# ============================================================
# 3. MRI WINDOW / LEVEL
# ============================================================

def normalize_slice(
    image,
    window_level=None,
    window_width=None
):

    image = np.asarray(image, dtype=np.float32)

    if window_level is None or window_width is None:
        low = np.percentile(image, 1)
        high = np.percentile(image, 99)
    else:
        low = window_level - window_width / 2
        high = window_level + window_width / 2

    if high <= low:
        high = low + 1

    image = np.clip(image, low, high)
    image = (image - low) / (high - low)

    return (image * 255).astype(np.uint8)


# ============================================================
# 4. 2D SEGMENTATION OVERLAY
# ============================================================

def make_overlay(
    gray_image,
    mask_slice,
    show_overlay=True
):

    gray_image = np.asarray(gray_image, dtype=np.uint8)

    rgb = np.stack(
        [gray_image, gray_image, gray_image],
        axis=-1
    )

    if show_overlay and mask_slice is not None:

        mask_binary = np.asarray(mask_slice) > 0

        if mask_binary.shape == gray_image.shape:
            rgb[mask_binary] = (
                0.35 * rgb[mask_binary] +
                0.65 * np.array([70, 235, 120])
            ).astype(np.uint8)

    return Image.fromarray(rgb)


# ============================================================
# 5. DISPLAY 2D MRI VIEW
# ============================================================

def display_view(
    image,
    mask_slice,
    title,
    header_class,
    show_overlay,
    window_level,
    window_width,
    spacing_y,
    spacing_x,
    slice_number,
    total_slices
):

    st.markdown(
        f'<div class="view-header {header_class}">'
        f'{title} | {slice_number + 1}/{total_slices}'
        f'</div>',
        unsafe_allow_html=True
    )

    gray = normalize_slice(
        image,
        window_level,
        window_width
    )

    overlay = make_overlay(
        gray,
        mask_slice,
        show_overlay
    )

    overlay = physical_resize(
        np.asarray(overlay),
        spacing_y,
        spacing_x
    )

    st.image(
        overlay,
        use_container_width=True
    )

    st.markdown(
        '<div class="view-footer">'
        'MRI | Segmentation overlay'
        '</div>',
        unsafe_allow_html=True
    )


# ============================================================
# 6. CONVERT MESH TO PHYSICAL COORDINATES
# ============================================================

def mesh_to_physical_coordinates(
    mesh,
    affine,
    spacing
):
    """
    Convert mesh vertices from LPS world coordinates back to
    local voxel-oriented millimetre coordinates.

    The MRI planes are displayed in this local coordinate system.
    This conversion aligns the mesh with those planes.
    """

    vertices = np.asarray(
        mesh.vertices,
        dtype=np.float64
    )

    spacing_z, spacing_y, spacing_x = spacing

    if affine is not None:

        inverse_affine = np.linalg.inv(
            np.asarray(affine, dtype=np.float64)
        )

        homogeneous = np.column_stack([
            vertices,
            np.ones(len(vertices))
        ])

        voxel_vertices = (
            inverse_affine @ homogeneous.T
        ).T[:, :3]

    else:

        voxel_vertices = vertices.copy()

        voxel_vertices[:, 0] /= spacing_x
        voxel_vertices[:, 1] /= spacing_y
        voxel_vertices[:, 2] /= spacing_z

    physical_vertices = voxel_vertices.copy()

    physical_vertices[:, 0] *= spacing_x
    physical_vertices[:, 1] *= spacing_y
    physical_vertices[:, 2] *= spacing_z

    return physical_vertices


# ============================================================
# 7. BUILD 3D MRI PLANES WITH SEGMENTATION OVERLAY
# ============================================================

def add_mri_planes(
    fig,
    vol,
    mask,
    axial_index,
    coronal_index,
    sagittal_index,
    spacing,
    show_overlay=True,
    window_level=None,
    window_width=None
):

    depth, height, width = vol.shape

    spacing_z, spacing_y, spacing_x = spacing

    step_z = max(1, depth // 45)
    step_y = max(1, height // 65)
    step_x = max(1, width // 65)

    green_colorscale = [
        [0.0, "black"],
        [0.25, "#808080"],
        [0.5, "white"],
        [0.501, "#46EB78"],
        [1.0, "#46EB78"]
    ]

    def make_plane_color(image, mask_slice):

        gray = normalize_slice(
            image,
            window_level,
            window_width
        ).astype(np.float32)

        color_values = gray.copy()

        if show_overlay and mask_slice is not None:

            mask_binary = np.asarray(mask_slice) > 0

            if mask_binary.shape == gray.shape:
                color_values[mask_binary] = 510

        return color_values

    # AXIAL PLANE

    axial = vol[
        axial_index,
        ::step_y,
        ::step_x
    ]

    axial_mask = None

    if mask is not None:
        axial_mask = mask[
            axial_index,
            ::step_y,
            ::step_x
        ]

    axial_color = make_plane_color(
        axial,
        axial_mask
    )

    y = (
        np.arange(0, height, step_y)[:axial.shape[0]]
        * spacing_y
    )

    x = (
        np.arange(0, width, step_x)[:axial.shape[1]]
        * spacing_x
    )

    xx, yy = np.meshgrid(x, y)

    fig.add_trace(
        go.Surface(
            x=xx,
            y=yy,
            z=np.full_like(
                xx,
                axial_index * spacing_z
            ),
            surfacecolor=axial_color,
            colorscale=green_colorscale,
            cmin=0,
            cmax=510,
            opacity=0.95,
            showscale=False,
            name="Axial MRI + Segmentation",
            hoverinfo="skip"
        )
    )

    # CORONAL PLANE

    coronal = vol[
        ::step_z,
        coronal_index,
        ::step_x
    ]

    coronal_mask = None

    if mask is not None:
        coronal_mask = mask[
            ::step_z,
            coronal_index,
            ::step_x
        ]

    coronal_color = make_plane_color(
        coronal,
        coronal_mask
    )

    z = (
        np.arange(0, depth, step_z)[:coronal.shape[0]]
        * spacing_z
    )

    x = (
        np.arange(0, width, step_x)[:coronal.shape[1]]
        * spacing_x
    )

    xx, zz = np.meshgrid(x, z)

    fig.add_trace(
        go.Surface(
            x=xx,
            y=np.full_like(
                xx,
                coronal_index * spacing_y
            ),
            z=zz,
            surfacecolor=coronal_color,
            colorscale=green_colorscale,
            cmin=0,
            cmax=510,
            opacity=0.95,
            showscale=False,
            name="Coronal MRI + Segmentation",
            hoverinfo="skip"
        )
    )

    # SAGITTAL PLANE

    sagittal = vol[
        ::step_z,
        ::step_y,
        sagittal_index
    ]

    sagittal_mask = None

    if mask is not None:
        sagittal_mask = mask[
            ::step_z,
            ::step_y,
            sagittal_index
        ]

    sagittal_color = make_plane_color(
        sagittal,
        sagittal_mask
    )

    z = (
        np.arange(0, depth, step_z)[:sagittal.shape[0]]
        * spacing_z
    )

    y = (
        np.arange(0, height, step_y)[:sagittal.shape[1]]
        * spacing_y
    )

    yy, zz = np.meshgrid(y, z)

    fig.add_trace(
        go.Surface(
            x=np.full_like(
                yy,
                sagittal_index * spacing_x
            ),
            y=yy,
            z=zz,
            surfacecolor=sagittal_color,
            colorscale=green_colorscale,
            cmin=0,
            cmax=510,
            opacity=0.95,
            showscale=False,
            name="Sagittal MRI + Segmentation",
            hoverinfo="skip"
        )
    )


# ============================================================
# 8. ORIENTATION AXES
# ============================================================

def add_orientation_axes(fig, vol, spacing):

    depth, height, width = vol.shape

    spacing_z, spacing_y, spacing_x = spacing

    center_x = width * spacing_x / 2
    center_y = height * spacing_y / 2
    center_z = depth * spacing_z / 2

    axis_length = min(
        width * spacing_x,
        height * spacing_y,
        depth * spacing_z
    ) * 0.30

    axes = [
        (
            "X",
            [center_x, center_x + axis_length],
            [center_y, center_y],
            [center_z, center_z]
        ),
        (
            "Y",
            [center_x, center_x],
            [center_y, center_y + axis_length],
            [center_z, center_z]
        ),
        (
            "Z",
            [center_x, center_x],
            [center_y, center_y],
            [center_z, center_z + axis_length]
        )
    ]

    for name, x, y, z in axes:

        fig.add_trace(
            go.Scatter3d(
                x=x,
                y=y,
                z=z,
                mode="lines+text",
                line=dict(width=5),
                text=["", name],
                textposition="top center",
                showlegend=False,
                hoverinfo="skip"
            )
        )


# ============================================================
# 9. COMBINED 3D VIEW
# ============================================================

def create_3d_view(
    vol,
    mask,
    mesh,
    affine,
    spacing,
    axial_index,
    coronal_index,
    sagittal_index,
    show_overlay=True,
    window_level=None,
    window_width=None,
    show_mesh=True,
    show_axes=True
):

    fig = go.Figure()

    spacing_z, spacing_y, spacing_x = spacing

    depth, height, width = vol.shape

    add_mri_planes(
        fig,
        vol,
        mask,
        axial_index,
        coronal_index,
        sagittal_index,
        spacing,
        show_overlay,
        window_level,
        window_width
    )

    if mesh is not None and show_mesh:

        vertices = mesh_to_physical_coordinates(
            mesh,
            affine,
            spacing
        )

        faces = np.asarray(mesh.faces)

        fig.add_trace(
            go.Mesh3d(
                x=vertices[:, 0],
                y=vertices[:, 1],
                z=vertices[:, 2],
                i=faces[:, 0],
                j=faces[:, 1],
                k=faces[:, 2],
                color="#A78BFA",
                opacity=0.45,
                name="Segmentation Mesh",
                flatshading=False,
                hovertemplate=(
                    "X: %{x:.1f} mm<br>"
                    "Y: %{y:.1f} mm<br>"
                    "Z: %{z:.1f} mm"
                    "<extra></extra>"
                )
            )
        )

    if show_axes:
        add_orientation_axes(
            fig,
            vol,
            spacing
        )

    # ORTHOGONAL VIEW SIZE ADJUSTMENT

    fig.update_layout(
        height=680,
        autosize=True,
        margin=dict(l=0, r=0, t=5, b=5),
        paper_bgcolor="#111D32",
        plot_bgcolor="#111D32",
        showlegend=False,

        scene=dict(
            bgcolor="#111D32",

            xaxis=dict(
                title="X (mm)",
                range=[0, width * spacing_x],
                color="#E2E8F0",
                gridcolor="#344B6D",
                backgroundcolor="#111D32"
            ),

            yaxis=dict(
                title="Y (mm)",
                range=[0, height * spacing_y],
                color="#E2E8F0",
                gridcolor="#344B6D",
                backgroundcolor="#111D32"
            ),

            zaxis=dict(
                title="Z (mm)",
                range=[0, depth * spacing_z],
                color="#E2E8F0",
                gridcolor="#344B6D",
                backgroundcolor="#111D32"
            ),

            # Preserve true physical proportions.
            aspectmode="data",

            camera=dict(
                eye=dict(x=1.5, y=-1.7, z=1.3)
            )
        )
    )

    return fig


# ============================================================
# 10. MAIN DASHBOARD
# ============================================================

def render():

    dashboard_style()

    vol = st.session_state.get("vol")
    mask = st.session_state.get("mask")
    spacing = st.session_state.get("spacing")
    affine = st.session_state.get("affine")
    mesh = st.session_state.get("mesh")

    if vol is None:

        st.warning(
            "Please upload an MRI volume before opening the dashboard."
        )
        return

    vol = np.asarray(vol)

    if vol.ndim != 3:
        st.error("The uploaded MRI must be a 3D volume.")
        return

    depth, height, width = vol.shape

    if spacing is None:
        spacing = (1.0, 1.0, 1.0)

    spacing = tuple(float(x) for x in spacing)

    if len(spacing) != 3 or not all(
        np.isfinite(x) and x > 0 for x in spacing
    ):
        st.error("MRI spacing information is invalid.")
        return

    spacing_z, spacing_y, spacing_x = spacing

    if mask is not None:

        mask = np.asarray(mask)

        if mask.shape != vol.shape:
            st.error(
                "MRI and segmentation dimensions do not match."
            )
            return

    # DASHBOARD PAGE TITLE

    st.markdown(
        """
        <div class="workstation-title">
            Four-Up MRI Dashboard
        </div>
        <div class="workstation-subtitle">
            Axial | Coronal | Sagittal | 3D Visualization
        </div>
        """,
        unsafe_allow_html=True
    )

    # LEFT CONTROL PANEL

    with st.sidebar:

        st.markdown("## Slice Controllers")
        st.caption("MRI Navigation")

        axial_index = st.slider(
            "🔴 Axial",
            0,
            depth - 1,
            depth // 2,
            key="slicer_axial"
        )

        coronal_index = st.slider(
            "🟢 Coronal",
            0,
            height - 1,
            height // 2,
            key="slicer_coronal"
        )

        sagittal_index = st.slider(
            "🟡 Sagittal",
            0,
            width - 1,
            width // 2,
            key="slicer_sagittal"
        )

        st.divider()

        st.markdown("## Display Controls")

        show_overlay = st.checkbox(
            "Show segmentation overlay",
            value=True,
            key="slicer_overlay"
        )

        show_mesh = st.checkbox(
            "Show 3D segmentation",
            value=True,
            key="slicer_mesh"
        )

        show_axes = st.checkbox(
            "Show orientation axes",
            value=True,
            key="slicer_axes"
        )

        st.divider()

        st.markdown("## Image Window / Level")

        vmin = float(np.min(vol))
        vmax = float(np.max(vol))

        if not np.isfinite(vmin) or not np.isfinite(vmax):
            st.error("MRI contains invalid intensity values.")
            return

        if vmax <= vmin:
            vmax = vmin + 1.0

        default_level = (vmin + vmax) / 2
        default_width = max(vmax - vmin, 2.0)

        window_level = st.slider(
            "Window Level",
            min_value=vmin,
            max_value=vmax,
            value=default_level,
            key="slicer_level"
        )

        window_width = st.slider(
            "Window Width",
            min_value=1.0,
            max_value=default_width,
            value=default_width,
            key="slicer_width"
        )

        st.divider()

        st.markdown("## Reconstruction")

        if st.button(
            "Generate 3D Reconstruction",
            use_container_width=True
        ):

            if mask is None:

                st.error("Upload a segmentation mask first.")

            elif np.count_nonzero(mask) == 0:

                st.error("The segmentation mask is empty.")

            else:

                try:

                    with st.spinner("Generating 3D mesh..."):

                        new_mesh = reconstruct_mesh(
                            mask=mask,
                            spacing=spacing,
                            affine=affine
                        )

                        if new_mesh is None or new_mesh.is_empty:
                            st.error("Unable to generate a 3D mesh.")
                        else:
                            st.session_state["mesh"] = new_mesh
                            st.session_state["original_mesh"] = (
                                new_mesh.copy()
                            )

                            st.success("3D reconstruction generated.")
                            st.rerun()

                except Exception as error:

                    st.error(
                        f"Reconstruction failed: {error}"
                    )

        st.divider()

        st.markdown("## Study Information")

        st.caption("Modality: MRI")

        st.caption(
            f"Volume: {width} × {height} × {depth}"
        )

        st.caption(
            f"Spacing: {spacing_x:.3f}, "
            f"{spacing_y:.3f}, {spacing_z:.3f} mm"
        )

        st.caption(
            "Segmentation: Available"
            if mask is not None
            else "Segmentation: Not loaded"
        )

        st.caption(
            "3D Model: Generated"
            if mesh is not None
            else "3D Model: Not generated"
        )

        if mask is not None:
            st.caption(
                f"Mask foreground voxels: "
                f"{np.count_nonzero(mask):,}"
            )

    # EXTRACT SLICES

    axial = vol[axial_index, :, :]
    coronal = vol[:, coronal_index, :]
    sagittal = vol[:, :, sagittal_index]

    axial_mask = None
    coronal_mask = None
    sagittal_mask = None

    if mask is not None:

        axial_mask = mask[axial_index, :, :]
        coronal_mask = mask[:, coronal_index, :]
        sagittal_mask = mask[:, :, sagittal_index]

    # FOUR-UP MEDICAL VIEW

    top_left, top_right = st.columns(2, gap="small")

    with top_left:

        display_view(
            axial,
            axial_mask,
            "RED | AXIAL VIEW",
            "axial-header",
            show_overlay,
            window_level,
            window_width,
            spacing_y,
            spacing_x,
            axial_index,
            depth
        )

    with top_right:

        st.markdown(
            '<div class="view-header three-d-header">'
            '3D VIEW | ORTHOGONAL MRI PLANES'
            '</div>',
            unsafe_allow_html=True
        )

        fig = create_3d_view(
            vol,
            mask,
            mesh,
            affine,
            spacing,
            axial_index,
            coronal_index,
            sagittal_index,
            show_overlay,
            window_level,
            window_width,
            show_mesh,
            show_axes
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "displayModeBar": True,
                "scrollZoom": True,
                "displaylogo": False
            },
            key="slicer_3d_view"
        )

        st.markdown(
            '<div class="view-footer">'
            '3D MRI Planes | Segmentation Surface'
            '</div>',
            unsafe_allow_html=True
        )

    # BOTTOM ROW

    bottom_left, bottom_right = st.columns(
        2,
        gap="small"
    )

    with bottom_left:

        display_view(
            coronal,
            coronal_mask,
            "GREEN | CORONAL VIEW",
            "coronal-header",
            show_overlay,
            window_level,
            window_width,
            spacing_z,
            spacing_x,
            coronal_index,
            height
        )

    with bottom_right:

        display_view(
            sagittal,
            sagittal_mask,
            "YELLOW | SAGITTAL VIEW",
            "sagittal-header",
            show_overlay,
            window_level,
            window_width,
            spacing_z,
            spacing_y,
            sagittal_index,
            width
        )

    # MESH METRICS

    if mesh is not None:

        st.divider()
        st.markdown("### 3D Reconstruction Information")

        m1, m2, m3, m4 = st.columns(4)

        m1.metric(
            "Vertices",
            f"{len(mesh.vertices):,}"
        )

        m2.metric(
            "Faces",
            f"{len(mesh.faces):,}"
        )

        m3.metric(
            "Surface Area",
            f"{mesh.area:,.2f} mm²"
        )

        m4.metric(
            "Watertight",
            "Yes" if mesh.is_watertight else "No"
        )

    # FOOTER

    st.markdown(
        """
        <div style="
            text-align:center;
            color:#8298B5;
            font-size:10px;
            padding:8px;
        ">
            PAS-3D Research Prototype |
            MRI Visualization and 3D Reconstruction |
            Not validated for clinical diagnosis
        </div>
        """,
        unsafe_allow_html=True
    )