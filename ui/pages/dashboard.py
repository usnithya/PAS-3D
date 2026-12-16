import streamlit as st
import numpy as np
import plotly.graph_objects as go
from PIL import Image

from core.reconstruction import reconstruct_mesh
from ui.theme import page_header, section_header


def normalize_slice(image, level=None, width=None):
    image = np.asarray(image, dtype=np.float32)
    if level is None or width is None:
        low, high = np.percentile(image, 1), np.percentile(image, 99)
    else:
        low, high = level - width / 2, level + width / 2
    if high <= low:
        high = low + 1
    image = np.clip(image, low, high)
    return ((image - low) / (high - low) * 255).astype(np.uint8)


def make_overlay(gray, mask_slice, show_overlay=True):
    rgb = np.stack([gray, gray, gray], axis=-1)
    if show_overlay and mask_slice is not None:
        binary = np.asarray(mask_slice) > 0
        if binary.shape == gray.shape:
            rgb[binary] = (
                0.35 * rgb[binary] + 0.65 * np.array([70, 235, 120])
            ).astype(np.uint8)
    return Image.fromarray(rgb)


def physical_resize(image, spacing_y, spacing_x, max_dimension=520):
    image = np.asarray(image)
    physical_h = image.shape[0] * spacing_y
    physical_w = image.shape[1] * spacing_x
    aspect = physical_w / max(physical_h, 1e-8)
    if aspect >= 1:
        new_w, new_h = max_dimension, max(1, int(max_dimension / aspect))
    else:
        new_h, new_w = max_dimension, max(1, int(max_dimension * aspect))
    return Image.fromarray(image).resize(
        (new_w, new_h), Image.Resampling.BILINEAR
    )


def display_view(
    image,
    mask_slice,
    title,
    header_class,
    show_overlay,
    level,
    width,
    spacing_y,
    spacing_x,
    slice_number,
    total,
):
    overlay_state = "Overlay: ON" if (show_overlay and mask_slice is not None) else "Overlay: OFF"
    st.markdown(
        f'<div class="pacs-viewport-header {header_class}">'
        f'<span>{title}</span>'
        f'<span class="pacs-slice-badge">Slice {slice_number + 1} / {total}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )
    gray = normalize_slice(image, level, width)
    overlay = make_overlay(gray, mask_slice, show_overlay)
    overlay = physical_resize(np.asarray(overlay), spacing_y, spacing_x)
    st.image(overlay, use_container_width=True)
    st.markdown(
        f'<div class="pacs-viewport-footer">'
        f'<span>Spacing: {spacing_x:.2f} × {spacing_y:.2f} mm</span>'
        f'<span>{overlay_state}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


def mesh_to_local_xyz(mesh, affine, spacing_zyx):
    """
    Convert mesh physical LPS vertices back to the dashboard's local XYZ mm.
    The MRI planes use this same local coordinate system.
    """
    vertices = np.asarray(mesh.vertices, dtype=np.float64)
    sz, sy, sx = spacing_zyx
    if affine is not None:
        inv = np.linalg.inv(np.asarray(affine, dtype=np.float64))
        homogeneous = np.column_stack((vertices, np.ones(len(vertices))))
        voxel_xyz = (inv @ homogeneous.T).T[:, :3]
    else:
        voxel_xyz = vertices / np.array([sx, sy, sz])
    return voxel_xyz * np.array([sx, sy, sz])


def _plane_colors(image, mask_slice, show_overlay, level, width):
    gray = normalize_slice(image, level, width).astype(np.float32)
    colors = gray.copy()
    if show_overlay and mask_slice is not None:
        binary = np.asarray(mask_slice) > 0
        if binary.shape == gray.shape:
            colors[binary] = 510
    return colors


def add_mri_planes(fig, vol, mask, zi, yi, xi, spacing, show_overlay, level, width):
    depth, height, width_px = vol.shape
    sz, sy, sx = spacing
    step_z = max(1, depth // 45)
    step_y = max(1, height // 65)
    step_x = max(1, width_px // 65)

    colorscale = [
        [0.0, "black"],
        [0.25, "#808080"],
        [0.5, "white"],
        [0.501, "#46EB78"],
        [1.0, "#46EB78"],
    ]

    # AXIAL: array rows Y, columns X; plane coordinate X/Y at fixed Z.
    im = vol[zi, ::step_y, ::step_x]
    ma = mask[zi, ::step_y, ::step_x] if mask is not None else None
    color = _plane_colors(im, ma, show_overlay, level, width)
    y = np.arange(0, height, step_y)[: im.shape[0]] * sy
    x = np.arange(0, width_px, step_x)[: im.shape[1]] * sx
    xx, yy = np.meshgrid(x, y)
    fig.add_trace(
        go.Surface(
            x=xx,
            y=yy,
            z=np.full_like(xx, zi * sz),
            surfacecolor=color,
            colorscale=colorscale,
            cmin=0,
            cmax=510,
            opacity=0.95,
            showscale=False,
            name="Axial MRI",
        )
    )

    # CORONAL: array rows Z, columns X; plane coordinate X/Z at fixed Y.
    im = vol[::step_z, yi, ::step_x]
    ma = mask[::step_z, yi, ::step_x] if mask is not None else None
    color = _plane_colors(im, ma, show_overlay, level, width)
    z = np.arange(0, depth, step_z)[: im.shape[0]] * sz
    x = np.arange(0, width_px, step_x)[: im.shape[1]] * sx
    xx, zz = np.meshgrid(x, z)
    fig.add_trace(
        go.Surface(
            x=xx,
            y=np.full_like(xx, yi * sy),
            z=zz,
            surfacecolor=color,
            colorscale=colorscale,
            cmin=0,
            cmax=510,
            opacity=0.95,
            showscale=False,
            name="Coronal MRI",
        )
    )

    # SAGITTAL: array rows Z, columns Y; plane coordinate Y/Z at fixed X.
    im = vol[::step_z, ::step_y, xi]
    ma = mask[::step_z, ::step_y, xi] if mask is not None else None
    color = _plane_colors(im, ma, show_overlay, level, width)
    z = np.arange(0, depth, step_z)[: im.shape[0]] * sz
    y = np.arange(0, height, step_y)[: im.shape[1]] * sy
    yy, zz = np.meshgrid(y, z)
    fig.add_trace(
        go.Surface(
            x=np.full_like(yy, xi * sx),
            y=yy,
            z=zz,
            surfacecolor=color,
            colorscale=colorscale,
            cmin=0,
            cmax=510,
            opacity=0.95,
            showscale=False,
            name="Sagittal MRI",
        )
    )


def add_orientation_axes(fig, vol, spacing):
    depth, height, width = vol.shape
    sz, sy, sx = spacing
    cx, cy, cz = width * sx / 2, height * sy / 2, depth * sz / 2
    length = min(width * sx, height * sy, depth * sz) * 0.30
    for name, x, y, z in [
        ("X", [cx, cx + length], [cy, cy], [cz, cz]),
        ("Y", [cx, cx], [cy, cy + length], [cz, cz]),
        ("Z", [cx, cx], [cy, cy], [cz, cz + length]),
    ]:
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
                hoverinfo="skip",
            )
        )


def create_3d_view(
    vol,
    mask,
    mesh,
    affine,
    spacing,
    zi,
    yi,
    xi,
    show_overlay=True,
    level=None,
    width=None,
    show_mesh=True,
    show_axes=True,
):
    fig = go.Figure()
    sz, sy, sx = spacing
    depth, height, width_px = vol.shape

    add_mri_planes(
        fig, vol, mask, zi, yi, xi, spacing, show_overlay, level, width
    )

    if mesh is not None and show_mesh:
        vertices = mesh_to_local_xyz(mesh, affine, spacing)
        faces = np.asarray(mesh.faces)
        fig.add_trace(
            go.Mesh3d(
                x=vertices[:, 0],
                y=vertices[:, 1],
                z=vertices[:, 2],
                i=faces[:, 0],
                j=faces[:, 1],
                k=faces[:, 2],
                color="#8B5CF6",
                opacity=0.45,
                name="Segmentation Mesh",
                flatshading=False,
                hovertemplate="X: %{x:.2f} mm<br>Y: %{y:.2f} mm<br>Z: %{z:.2f} mm<extra></extra>",
            )
        )

    if show_axes:
        add_orientation_axes(fig, vol, spacing)

    # View down the positive Z direction. Y is screen-up; X is horizontal.
    # This keeps Z as depth rather than making it the vertical screen axis.
    fig.update_layout(
        height=640,
        autosize=True,
        margin=dict(l=0, r=0, t=4, b=4),
        paper_bgcolor="#04070D",
        plot_bgcolor="#04070D",
        showlegend=False,
        scene=dict(
            bgcolor="#04070D",
            xaxis=dict(
                title="X (mm)",
                range=[0, width_px * sx],
                color="#94A3B8",
                gridcolor="#1D2C44",
                backgroundcolor="#04070D",
            ),
            yaxis=dict(
                title="Y (mm)",
                range=[0, height * sy],
                color="#94A3B8",
                gridcolor="#1D2C44",
                backgroundcolor="#04070D",
            ),
            zaxis=dict(
                title="Z (mm)",
                range=[0, depth * sz],
                color="#94A3B8",
                gridcolor="#1D2C44",
                backgroundcolor="#04070D",
            ),
            aspectmode="data",
            camera=dict(
                eye=dict(x=0, y=0, z=2.5),
                up=dict(x=0, y=1, z=0),
                center=dict(x=0, y=0, z=0),
            ),
        ),
    )
    return fig


def render():
    vol = st.session_state.get("vol")
    mask = st.session_state.get("mask")
    spacing = st.session_state.get("spacing")
    affine = st.session_state.get("affine")
    mesh = st.session_state.get("mesh")

    if vol is None:
        page_header(
            "Four-Up Multi-Planar Dashboard",
            "Synchronized Axial, Coronal, Sagittal, and 3D orthogonal reconstruction workstation.",
            eyebrow="PACS Multi-Planar Review",
            badge="4-Up Viewport",
        )
        st.warning("Please upload an MRI volume in the MRI Upload module before opening the dashboard.")
        return

    vol = np.asarray(vol)
    if vol.ndim != 3:
        st.error("The uploaded MRI must be a 3D volume.")
        return

    depth, height, width = vol.shape
    if spacing is None:
        spacing = (1.0, 1.0, 1.0)
    spacing = tuple(float(v) for v in spacing)
    if len(spacing) != 3 or not all(np.isfinite(v) and v > 0 for v in spacing):
        st.error("MRI spacing information is invalid.")
        return

    sz, sy, sx = spacing
    dimensions_xyz = (width, height, depth)

    if mask is not None:
        mask = np.asarray(mask)
        if mask.shape != vol.shape:
            st.error("MRI and segmentation dimensions do not match.")
            return

    page_header(
        "Four-Up Multi-Planar Dashboard",
        "Synchronized Axial, Coronal, Sagittal, and 3D orthogonal slice visualization.",
        eyebrow="PACS Multi-Planar Review",
        badge=f"{width}×{height}×{depth} vx",
    )

    with st.sidebar:
        st.divider()
        st.markdown("## Slice Navigation")
        st.caption("Orthogonal Plane Indices")
        zi = st.slider("Axial Plane (Z)", 0, depth - 1, depth // 2, key="slicer_axial")
        yi = st.slider("Coronal Plane (Y)", 0, height - 1, height // 2, key="slicer_coronal")
        xi = st.slider("Sagittal Plane (X)", 0, width - 1, width // 2, key="slicer_sagittal")

        st.divider()
        st.markdown("## Viewport Layers")
        show_overlay = st.checkbox("Segmentation overlay", True, key="slicer_overlay")
        show_mesh = st.checkbox("3D segmentation surface", True, key="slicer_mesh")
        show_axes = st.checkbox("LPS orientation axes", True, key="slicer_axes")

        st.divider()
        st.markdown("## Window / Level")
        vmin, vmax = float(np.min(vol)), float(np.max(vol))
        if not np.isfinite(vmin) or not np.isfinite(vmax):
            st.error("MRI contains invalid intensity values.")
            return
        if vmax <= vmin:
            vmax = vmin + 1.0
        level_default = (vmin + vmax) / 2
        width_default = max(vmax - vmin, 2.0)
        level = st.slider("Window Level (WL)", vmin, vmax, level_default, key="slicer_level")
        window_width = st.slider("Window Width (WW)", 1.0, width_default, width_default, key="slicer_width")

        st.divider()
        st.markdown("## 3D Reconstruction")
        if st.button("Generate 3D Reconstruction", type="primary", use_container_width=True):
            if mask is None:
                st.error("Upload a segmentation mask first.")
            else:
                try:
                    with st.spinner("Generating 3D mesh..."):
                        new_mesh = reconstruct_mesh(
                            mask=mask,
                            spacing=spacing,
                            affine=affine,
                            array_order="ZYX",
                        )
                    if new_mesh is None or new_mesh.is_empty:
                        st.error("Unable to generate a 3D mesh.")
                    else:
                        st.session_state["mesh"] = new_mesh
                        st.session_state["original_mesh"] = new_mesh.copy()
                        st.session_state["_dash_recon_ok"] = True
                        st.rerun()
                except Exception as exc:
                    st.error(f"Reconstruction failed: {exc}")
        if st.session_state.pop("_dash_recon_ok", False):
            st.success("3D reconstruction generated.")

        st.divider()
        st.markdown("## Study Telemetry")
        st.caption(f"Modality: MRI · XYZ: {dimensions_xyz}")
        st.caption(f"Spacing: ({sx:.3f}, {sy:.3f}, {sz:.3f}) mm")
        st.caption(f"Array Order (ZYX): {vol.shape}")

    axial = vol[zi, :, :]
    coronal = vol[:, yi, :]
    sagittal = vol[:, :, xi]
    axial_mask = mask[zi, :, :] if mask is not None else None
    coronal_mask = mask[:, yi, :] if mask is not None else None
    sagittal_mask = mask[:, :, xi] if mask is not None else None

    left, right = st.columns(2, gap="small")
    with left:
        display_view(
            axial,
            axial_mask,
            "AXIAL · Z-PLANE",
            "pacs-axial",
            show_overlay,
            level,
            window_width,
            sy,
            sx,
            zi,
            depth,
        )
    with right:
        mesh_state = "Surface: ON" if (mesh is not None and show_mesh) else "Surface: OFF"
        st.markdown(
            '<div class="pacs-viewport-header pacs-3d">'
            '<span>3D ORTHOGONAL VOLUME</span>'
            '<span class="pacs-slice-badge">LPS Space</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        fig = create_3d_view(
            vol,
            mask,
            mesh,
            affine,
            spacing,
            zi,
            yi,
            xi,
            show_overlay,
            level,
            window_width,
            show_mesh,
            show_axes,
        )
        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": True, "scrollZoom": True, "displaylogo": False},
            key="slicer_3d_view",
        )
        st.markdown(
            f'<div class="pacs-viewport-footer">'
            f'<span>Orthogonal Planes: Z={zi+1}, Y={yi+1}, X={xi+1}</span>'
            f'<span>{mesh_state}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    bottom_left, bottom_right = st.columns(2, gap="small")
    with bottom_left:
        display_view(
            coronal,
            coronal_mask,
            "CORONAL · Y-PLANE",
            "pacs-coronal",
            show_overlay,
            level,
            window_width,
            sz,
            sx,
            yi,
            height,
        )
    with bottom_right:
        display_view(
            sagittal,
            sagittal_mask,
            "SAGITTAL · X-PLANE",
            "pacs-sagittal",
            show_overlay,
            level,
            window_width,
            sz,
            sy,
            xi,
            width,
        )

    if mesh is not None:
        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
        section_header(
            "3D Reconstruction Telemetry",
            "Quantitative surface properties of the active placental mesh",
        )
        a, b, c, d = st.columns(4)
        a.metric("Vertices", f"{len(mesh.vertices):,}")
        b.metric("Faces", f"{len(mesh.faces):,}")
        c.metric("Surface Area", f"{mesh.area:,.2f} mm²")
        d.metric("Watertight", "Yes" if mesh.is_watertight else "No")
