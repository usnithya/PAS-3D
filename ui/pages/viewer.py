import streamlit as st
import numpy as np
from PIL import Image

from core.viewer2d import get_slice, get_slice_count
from ui.theme import page_header, section_header


# ============================================================
# PAS-3D VIEWER SETTINGS
# ============================================================

DISPLAY_WIDTH = 512
DISPLAY_HEIGHT = 512


# ============================================================
# 1. RESIZE MRI SLICE USING PHYSICAL SPACING
# ============================================================

def resize_slice(
    image,
    spacing_vertical,
    spacing_horizontal,
    resampling=Image.Resampling.LANCZOS,
):
    image = np.asarray(image)

    physical_height = image.shape[0] * spacing_vertical
    physical_width = image.shape[1] * spacing_horizontal

    aspect_ratio = physical_width / max(physical_height, 1e-8)

    if aspect_ratio >= 1:
        new_width = DISPLAY_WIDTH
        new_height = max(1, int(DISPLAY_WIDTH / aspect_ratio))
    else:
        new_height = DISPLAY_HEIGHT
        new_width = max(1, int(DISPLAY_HEIGHT * aspect_ratio))

    pil_image = Image.fromarray(image)
    return pil_image.resize((new_width, new_height), resampling)


# ============================================================
# 2. MRI INTENSITY NORMALIZATION
# ============================================================

def normalize_slice(image, window_level=None, window_width=None):
    image = np.asarray(image, dtype=np.float32)

    if image.size == 0:
        return np.zeros(image.shape, dtype=np.uint8)

    if window_level is None or window_width is None:
        low = np.percentile(image, 1)
        high = np.percentile(image, 99)
    else:
        window_width = max(float(window_width), 1.0)
        low = window_level - window_width / 2
        high = window_level + window_width / 2

    if high <= low:
        high = low + 1

    image = np.clip(image, low, high)
    image = (image - low) / (high - low)
    return (image * 255).astype(np.uint8)


# ============================================================
# 3. SEGMENTATION OVERLAY
# ============================================================

def make_overlay(image, mask, opacity=0.55):
    gray = np.asarray(image, dtype=np.uint8)
    rgb = np.stack([gray, gray, gray], axis=-1)

    if mask is None:
        return Image.fromarray(rgb)

    mask = np.asarray(mask)
    if mask.shape != gray.shape:
        return Image.fromarray(rgb)

    binary_mask = mask > 0
    green = np.array([70, 235, 120], dtype=np.float32)

    rgb_float = rgb.astype(np.float32)
    rgb_float[binary_mask] = (
        (1 - opacity) * rgb_float[binary_mask] + opacity * green
    )

    rgb = np.clip(rgb_float, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb)


# ============================================================
# 4. FIT IMAGE TO DISPLAY CANVAS
# ============================================================

def fit_to_canvas(image, width=DISPLAY_WIDTH, height=DISPLAY_HEIGHT):
    image = image.convert("RGB")
    image.thumbnail((width, height), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (width, height), (4, 7, 13))
    x_offset = (width - image.width) // 2
    y_offset = (height - image.height) // 2
    canvas.paste(image, (x_offset, y_offset))
    return canvas


# ============================================================
# 5. DISPLAY MRI VIEW
# ============================================================

def display_mri_view(
    title,
    header_class,
    image,
    mask_slice,
    spacing_vertical,
    spacing_horizontal,
    show_overlay,
    window_level,
    window_width,
    slice_index=None,
    slice_total=None,
):
    badge_html = (
        f'<span class="pacs-slice-badge">Slice {slice_index + 1} / {slice_total}</span>'
        if slice_index is not None and slice_total is not None
        else ""
    )

    st.markdown(
        f'<div class="pacs-viewport-header {header_class}">'
        f'<span>{title}</span>'
        f'{badge_html}'
        f'</div>',
        unsafe_allow_html=True,
    )

    normalized = normalize_slice(image, window_level, window_width)

    if show_overlay and mask_slice is not None:
        display_image = make_overlay(normalized, mask_slice)
    else:
        display_image = Image.fromarray(normalized)

    resized = resize_slice(display_image, spacing_vertical, spacing_horizontal)
    final_image = fit_to_canvas(resized)

    st.image(final_image, use_container_width=True)

    overlay_txt = "Overlay: ON" if (show_overlay and mask_slice is not None) else "Overlay: OFF"
    st.markdown(
        f'<div class="pacs-viewport-footer">'
        f'<span>Spacing: {spacing_horizontal:.2f} × {spacing_vertical:.2f} mm</span>'
        f'<span>{overlay_txt}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# 6. MAIN MRI VIEWER PAGE
# ============================================================

def render():
    vol = st.session_state.get("vol")
    mask = st.session_state.get("mask")
    spacing = st.session_state.get("spacing")

    if vol is None:
        page_header(
            "2D Multi-Planar MRI Viewer",
            "High-resolution axial, coronal, and sagittal slice inspection with physical aspect correction.",
            eyebrow="2D Radiological Review",
            badge="MPR Viewer",
        )
        st.warning("Please upload an MRI volume in the MRI Upload module before opening the 2D Viewer.")
        return

    vol = np.asarray(vol)
    if vol.ndim != 3:
        st.error("Invalid MRI volume. A 3D MRI volume is required.")
        return

    depth, height, width = vol.shape

    if spacing is None:
        spacing = (1.0, 1.0, 1.0)
    spacing = tuple(float(value) for value in spacing)
    if len(spacing) != 3 or not all(np.isfinite(value) and value > 0 for value in spacing):
        st.error("Invalid MRI pixel spacing information.")
        return

    spacing_z, spacing_y, spacing_x = spacing

    if mask is not None:
        mask = np.asarray(mask)
        if mask.shape != vol.shape:
            st.error("MRI and segmentation mask dimensions do not match.")
            return

    page_header(
        "2D Multi-Planar MRI Viewer",
        "High-resolution axial, coronal, and sagittal slice inspection with physical aspect ratio correction.",
        eyebrow="2D Radiological Review",
        badge=f"{width}×{height}×{depth} vx",
    )

    # --------------------------------------------------------
    # SIDEBAR CONTROLS
    # --------------------------------------------------------

    with st.sidebar:
        st.divider()
        st.markdown("## Slice Navigation")
        st.caption("Navigate anatomical MRI planes.")

        axial_count = get_slice_count(vol, "axial")
        coronal_count = get_slice_count(vol, "coronal")
        sagittal_count = get_slice_count(vol, "sagittal")

        axial_index = st.slider(
            "Axial Slice (Z)",
            min_value=0,
            max_value=max(0, axial_count - 1),
            value=min(depth // 2, max(0, axial_count - 1)),
            key="viewer_axial_slice",
        )

        coronal_index = st.slider(
            "Coronal Slice (Y)",
            min_value=0,
            max_value=max(0, coronal_count - 1),
            value=min(height // 2, max(0, coronal_count - 1)),
            key="viewer_coronal_slice",
        )

        sagittal_index = st.slider(
            "Sagittal Slice (X)",
            min_value=0,
            max_value=max(0, sagittal_count - 1),
            value=min(width // 2, max(0, sagittal_count - 1)),
            key="viewer_sagittal_slice",
        )

        st.divider()
        st.markdown("## Display Settings")
        show_overlay = st.checkbox(
            "Show segmentation overlay",
            value=True,
            key="viewer_overlay",
        )

        st.divider()
        st.markdown("## Window / Level")
        vmin = float(np.min(vol))
        vmax = float(np.max(vol))

        if not np.isfinite(vmin) or not np.isfinite(vmax):
            st.error("MRI contains invalid intensity values.")
            return

        if vmax <= vmin:
            vmax = vmin + 1.0

        default_level = (vmin + vmax) / 2
        default_width = max(vmax - vmin, 1.0)

        window_level = st.slider(
            "Window Level (WL)",
            min_value=vmin,
            max_value=vmax,
            value=default_level,
            key="viewer_intensity_level",
        )

        window_width = st.slider(
            "Window Width (WW)",
            min_value=1.0,
            max_value=default_width,
            value=default_width,
            key="viewer_intensity_window",
        )

        st.divider()
        st.markdown("## Study Summary")
        st.caption(f"Dimensions (XYZ): {width} × {height} × {depth}")
        st.caption(f"Spacing (XYZ): {spacing_x:.3f}, {spacing_y:.3f}, {spacing_z:.3f} mm")
        st.caption(
            "Segmentation: Available" if mask is not None else "Segmentation: Not loaded"
        )

    # --------------------------------------------------------
    # EXTRACT MRI & SEGMENTATION SLICES
    # --------------------------------------------------------

    axial_image = get_slice(vol, "axial", axial_index)
    coronal_image = get_slice(vol, "coronal", coronal_index)
    sagittal_image = get_slice(vol, "sagittal", sagittal_index)

    axial_mask = None
    coronal_mask = None
    sagittal_mask = None

    if mask is not None:
        axial_mask = get_slice(mask, "axial", axial_index)
        coronal_mask = get_slice(mask, "coronal", coronal_index)
        sagittal_mask = get_slice(mask, "sagittal", sagittal_index)

    # --------------------------------------------------------
    # FOUR-UP MRI DISPLAY
    # --------------------------------------------------------

    top_left, top_right = st.columns(2, gap="small")

    with top_left:
        display_mri_view(
            "AXIAL · Z-PLANE",
            "pacs-axial",
            axial_image,
            axial_mask,
            spacing_y,
            spacing_x,
            show_overlay,
            window_level,
            window_width,
            slice_index=axial_index,
            slice_total=axial_count,
        )

    with top_right:
        display_mri_view(
            "CORONAL · Y-PLANE",
            "pacs-coronal",
            coronal_image,
            coronal_mask,
            spacing_z,
            spacing_x,
            show_overlay,
            window_level,
            window_width,
            slice_index=coronal_index,
            slice_total=coronal_count,
        )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    bottom_left, bottom_right = st.columns(2, gap="small")

    with bottom_left:
        display_mri_view(
            "SAGITTAL · X-PLANE",
            "pacs-sagittal",
            sagittal_image,
            sagittal_mask,
            spacing_z,
            spacing_y,
            show_overlay,
            window_level,
            window_width,
            slice_index=sagittal_index,
            slice_total=sagittal_count,
        )

    with bottom_right:
        with st.container(border=True):
            section_header(
                "Study & Viewport Telemetry",
                "Active anatomical coordinates and intensity window parameters",
            )

            m1, m2 = st.columns(2)
            m1.metric("Volume Depth", f"{depth} slices")
            if mask is not None:
                fg_voxels = int(np.count_nonzero(mask))
                seg_vol_ml = fg_voxels * (spacing_x * spacing_y * spacing_z) / 1000.0
                m2.metric("Segmented Volume", f"{seg_vol_ml:.2f} mL")
            else:
                m2.metric("Segmentation", "Not Loaded")

            fg_display = f"{np.count_nonzero(mask):,} voxels" if mask is not None else "—"
            overlay_display = "Active (Green)" if (show_overlay and mask is not None) else "Disabled"

            st.markdown(
                (
                    f'<table class="pas-kv-table" style="margin-top:8px;">'
                    f'<tr><td class="pas-kv-label">Matrix Size (X × Y × Z)</td><td class="pas-kv-val">{width} × {height} × {depth}</td></tr>'
                    f'<tr><td class="pas-kv-label">Voxel Spacing (mm)</td><td class="pas-kv-val">{spacing_x:.3f} × {spacing_y:.3f} × {spacing_z:.3f}</td></tr>'
                    f'<tr><td class="pas-kv-label">Cursor Index (X, Y, Z)</td><td class="pas-kv-val">({sagittal_index + 1}, {coronal_index + 1}, {axial_index + 1})</td></tr>'
                    f'<tr><td class="pas-kv-label">Window Level / Width</td><td class="pas-kv-val">{window_level:.1f} / {window_width:.1f}</td></tr>'
                    f'<tr><td class="pas-kv-label">Foreground Voxels</td><td class="pas-kv-val">{fg_display}</td></tr>'
                    f'<tr><td class="pas-kv-label">Mask Overlay</td><td class="pas-kv-val">{overlay_display}</td></tr>'
                    f'</table>'
                ),
                unsafe_allow_html=True,
            )
