
import streamlit as st
import numpy as np

from PIL import Image
from core.viewer2d import get_slice, get_slice_count


# ============================================================
# PAS-3D VIEWER SETTINGS
# ============================================================

DISPLAY_WIDTH = 512
DISPLAY_HEIGHT = 512


# ============================================================
# 1. VIEWER THEME
# ============================================================

def viewer_style():

    st.markdown(
        """
        <style>
        .viewer-title {
            color: #60A5FA !important;
            font-size: 27px;
            font-weight: 750;
            margin-bottom: 4px;
        }

        .viewer-subtitle {
            color: #9BAEC8 !important;
            font-size: 13px;
            margin-bottom: 18px;
        }

        .viewer-panel {
            background: #111D32;
            border: 1px solid #263D5F;
            border-radius: 9px;
            padding: 8px;
            margin-bottom: 5px;
        }

        .viewer-panel-title {
            color: #FFFFFF !important;
            font-size: 14px;
            font-weight: 700;
            padding: 8px;
            border-radius: 5px;
            margin-bottom: 5px;
        }

        .axial-title {
            background: #752B39;
            border-left: 4px solid #F87171;
        }

        .coronal-title {
            background: #155E42;
            border-left: 4px solid #4ADE80;
        }

        .sagittal-title {
            background: #765B16;
            border-left: 4px solid #FACC15;
        }

        .viewer-info {
            color: #9BAEC8 !important;
            font-size: 11px;
            padding: 6px;
            text-align: center;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# 2. RESIZE MRI SLICE USING PHYSICAL SPACING
# ============================================================

def resize_slice(
    image,
    spacing_vertical,
    spacing_horizontal,
    resampling=Image.Resampling.LANCZOS
):

    image = np.asarray(image)

    physical_height = image.shape[0] * spacing_vertical
    physical_width = image.shape[1] * spacing_horizontal

    aspect_ratio = physical_width / max(
        physical_height, 1e-8
    )

    if aspect_ratio >= 1:

        new_width = DISPLAY_WIDTH

        new_height = max(
            1,
            int(DISPLAY_WIDTH / aspect_ratio)
        )

    else:

        new_height = DISPLAY_HEIGHT

        new_width = max(
            1,
            int(DISPLAY_HEIGHT * aspect_ratio)
        )

    pil_image = Image.fromarray(image)

    return pil_image.resize(
        (new_width, new_height),
        resampling
    )


# ============================================================
# 3. MRI INTENSITY NORMALIZATION
# ============================================================

def normalize_slice(
    image,
    window_level=None,
    window_width=None
):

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
# 4. SEGMENTATION OVERLAY
# ============================================================

def make_overlay(
    image,
    mask,
    opacity=0.55
):

    gray = np.asarray(image, dtype=np.uint8)

    rgb = np.stack(
        [gray, gray, gray],
        axis=-1
    )

    if mask is None:
        return Image.fromarray(rgb)

    mask = np.asarray(mask)

    if mask.shape != gray.shape:
        return Image.fromarray(rgb)

    binary_mask = mask > 0

    green = np.array(
        [70, 235, 120],
        dtype=np.float32
    )

    rgb_float = rgb.astype(np.float32)

    rgb_float[binary_mask] = (
        (1 - opacity) * rgb_float[binary_mask]
        + opacity * green
    )

    rgb = np.clip(
        rgb_float,
        0,
        255
    ).astype(np.uint8)

    return Image.fromarray(rgb)


# ============================================================
# 5. FIT IMAGE TO DISPLAY CANVAS
# ============================================================

def fit_to_canvas(
    image,
    width=DISPLAY_WIDTH,
    height=DISPLAY_HEIGHT
):

    image = image.convert("RGB")

    image.thumbnail(
        (width, height),
        Image.Resampling.LANCZOS
    )

    canvas = Image.new(
        "RGB",
        (width, height),
        (5, 9, 20)
    )

    x_offset = (width - image.width) // 2
    y_offset = (height - image.height) // 2

    canvas.paste(
        image,
        (x_offset, y_offset)
    )

    return canvas


# ============================================================
# 6. DISPLAY MRI VIEW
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
    window_width
):

    st.markdown(
        f"""
        <div class="viewer-panel-title {header_class}">
            {title}
        </div>
        """,
        unsafe_allow_html=True
    )

    normalized = normalize_slice(
        image,
        window_level,
        window_width
    )

    if show_overlay and mask_slice is not None:

        display_image = make_overlay(
            normalized,
            mask_slice
        )

    else:

        display_image = Image.fromarray(
            normalized
        )

    resized = resize_slice(
        display_image,
        spacing_vertical,
        spacing_horizontal
    )

    final_image = fit_to_canvas(resized)

    st.image(
        final_image,
        use_container_width=True
    )


# ============================================================
# 7. MAIN MRI VIEWER PAGE
# ============================================================

def render():

    viewer_style()

    # --------------------------------------------------------
    # GET DATA FROM SESSION STATE
    # --------------------------------------------------------

    vol = st.session_state.get("vol")

    mask = st.session_state.get("mask")

    spacing = st.session_state.get("spacing")

    if vol is None:

        st.warning(
            "Please upload an MRI volume before opening the 2D Viewer."
        )

        return

    vol = np.asarray(vol)

    if vol.ndim != 3:

        st.error(
            "Invalid MRI volume. A 3D MRI volume is required."
        )

        return

    depth, height, width = vol.shape

    # --------------------------------------------------------
    # SPACING
    # --------------------------------------------------------

    if spacing is None:

        spacing = (1.0, 1.0, 1.0)

    spacing = tuple(
        float(value) for value in spacing
    )

    if len(spacing) != 3 or not all(
        np.isfinite(value) and value > 0
        for value in spacing
    ):

        st.error("Invalid MRI pixel spacing information.")

        return

    spacing_z, spacing_y, spacing_x = spacing

    # --------------------------------------------------------
    # VALIDATE MASK
    # --------------------------------------------------------

    if mask is not None:

        mask = np.asarray(mask)

        if mask.shape != vol.shape:

            st.error(
                "MRI and segmentation mask dimensions do not match."
            )

            return

    # --------------------------------------------------------
    # PAGE TITLE
    # --------------------------------------------------------

    st.markdown(
        """
        <div class="viewer-title">
            2D MRI Viewer
        </div>

        <div class="viewer-subtitle">
            Axial | Coronal | Sagittal MRI Visualization
        </div>
        """,
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # SIDEBAR CONTROLS
    # --------------------------------------------------------

    with st.sidebar:

        st.markdown("## MRI Viewer Controls")

        st.caption("Navigate through MRI slices.")

        axial_count = get_slice_count(
            vol,
            "axial"
        )

        coronal_count = get_slice_count(
            vol,
            "coronal"
        )

        sagittal_count = get_slice_count(
            vol,
            "sagittal"
        )

        axial_index = st.slider(
            "Axial Slice",
            min_value=0,
            max_value=max(0, axial_count - 1),
            value=min(
                depth // 2,
                max(0, axial_count - 1)
            ),
            key="viewer_axial_slice"
        )

        coronal_index = st.slider(
            "Coronal Slice",
            min_value=0,
            max_value=max(0, coronal_count - 1),
            value=min(
                height // 2,
                max(0, coronal_count - 1)
            ),
            key="viewer_coronal_slice"
        )

        sagittal_index = st.slider(
            "Sagittal Slice",
            min_value=0,
            max_value=max(0, sagittal_count - 1),
            value=min(
                width // 2,
                max(0, sagittal_count - 1)
            ),
            key="viewer_sagittal_slice"
        )

        st.divider()

        st.markdown("## Display Settings")

        show_overlay = st.checkbox(
            "Show segmentation overlay",
            value=True,
            key="viewer_overlay"
        )

        st.divider()

        st.markdown("## Intensity Adjustment")

        vmin = float(np.min(vol))
        vmax = float(np.max(vol))

        if not np.isfinite(vmin) or not np.isfinite(vmax):

            st.error("MRI contains invalid intensity values.")

            return

        if vmax <= vmin:
            vmax = vmin + 1.0

        default_level = (vmin + vmax) / 2

        default_width = max(
            vmax - vmin,
            1.0
        )

        window_level = st.slider(
            "Window Level",
            min_value=vmin,
            max_value=vmax,
            value=default_level,
            key="viewer_intensity_level"
        )

        window_width = st.slider(
            "Window Width",
            min_value=1.0,
            max_value=default_width,
            value=default_width,
            key="viewer_intensity_window"
        )

        st.divider()

        st.markdown("## MRI Information")

        st.caption(
            f"Volume: {width} × {height} × {depth}"
        )

        st.caption(
            f"X spacing: {spacing_x:.3f} mm"
        )

        st.caption(
            f"Y spacing: {spacing_y:.3f} mm"
        )

        st.caption(
            f"Z spacing: {spacing_z:.3f} mm"
        )

        st.caption(
            "Segmentation: Available"
            if mask is not None
            else "Segmentation: Not available"
        )

    # --------------------------------------------------------
    # EXTRACT MRI SLICES
    # --------------------------------------------------------

    axial_image = get_slice(
        vol,
        "axial",
        axial_index
    )

    coronal_image = get_slice(
        vol,
        "coronal",
        coronal_index
    )

    sagittal_image = get_slice(
        vol,
        "sagittal",
        sagittal_index
    )

    # --------------------------------------------------------
    # EXTRACT SEGMENTATION SLICES
    # --------------------------------------------------------

    axial_mask = None
    coronal_mask = None
    sagittal_mask = None

    if mask is not None:

        axial_mask = get_slice(
            mask,
            "axial",
            axial_index
        )

        coronal_mask = get_slice(
            mask,
            "coronal",
            coronal_index
        )

        sagittal_mask = get_slice(
            mask,
            "sagittal",
            sagittal_index
        )

    # --------------------------------------------------------
    # FOUR-UP MRI DISPLAY
    # --------------------------------------------------------

    top_left, top_right = st.columns(
        2,
        gap="medium"
    )

    with top_left:

        st.markdown(
            '<div class="viewer-panel">',
            unsafe_allow_html=True
        )

        display_mri_view(
            "RED | AXIAL VIEW",
            "axial-title",
            axial_image,
            axial_mask,
            spacing_y,
            spacing_x,
            show_overlay,
            window_level,
            window_width
        )

        st.markdown(
            f'<div class="viewer-info">'
            f'Slice {axial_index + 1} of {axial_count}'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown("</div>", unsafe_allow_html=True)

    with top_right:

        st.markdown(
            '<div class="viewer-panel">',
            unsafe_allow_html=True
        )

        display_mri_view(
            "GREEN | CORONAL VIEW",
            "coronal-title",
            coronal_image,
            coronal_mask,
            spacing_z,
            spacing_x,
            show_overlay,
            window_level,
            window_width
        )

        st.markdown(
            f'<div class="viewer-info">'
            f'Slice {coronal_index + 1} of {coronal_count}'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown("</div>", unsafe_allow_html=True)

    bottom_left, bottom_right = st.columns(
        2,
        gap="medium"
    )

    with bottom_left:

        st.markdown(
            '<div class="viewer-panel">',
            unsafe_allow_html=True
        )

        display_mri_view(
            "YELLOW | SAGITTAL VIEW",
            "sagittal-title",
            sagittal_image,
            sagittal_mask,
            spacing_z,
            spacing_y,
            show_overlay,
            window_level,
            window_width
        )

        st.markdown(
            f'<div class="viewer-info">'
            f'Slice {sagittal_index + 1} of {sagittal_count}'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown("</div>", unsafe_allow_html=True)

    with bottom_right:

        st.markdown(
            '<div class="viewer-panel">',
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="viewer-panel-title">
                MRI STUDY DETAILS
            </div>
            """,
            unsafe_allow_html=True
        )

        st.metric(
            "MRI Volume Depth",
            f"{depth} slices"
        )

        st.metric(
            "Segmentation Voxels",
            f"{np.count_nonzero(mask):,}"
            if mask is not None
            else "Not available"
        )

        st.markdown(
            '<div class="viewer-info">'
            'PAS-3D | MRI Visualization Workstation'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown("</div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    st.divider()

    st.caption(
        "PAS-3D | 2D MRI Visualization | Research Prototype"
    )
