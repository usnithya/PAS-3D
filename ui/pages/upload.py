import os
import tempfile

import numpy as np
import streamlit as st

from core.io_loader import load_volume, load_mask
from ui.theme import page_header, section_header


def _save_uploaded(uploaded, suffix):
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded.getvalue())
        return tmp.name


def render():
    page_header(
        "Study Data Intake",
        "Load anatomical MRI volumes and corresponding placental segmentation masks with physical LPS geometry preservation.",
        eyebrow="Step 1 · Data Acquisition",
        badge="DICOM / NIfTI",
    )

    col_mri, col_mask = st.columns(2, gap="medium")

    with col_mri:
        with st.container(border=True):
            section_header(
                "1. MRI Volume Upload",
                "Accepted formats: .nii, .nii.gz, or compressed DICOM series (.zip)",
            )
            mri_file = st.file_uploader(
                "Select MRI volume (.nii, .nii.gz, or DICOM ZIP)",
                type=["nii", "gz", "zip"],
                key="pas_mri_upload",
            )
            if st.button("Load MRI Data", type="primary", use_container_width=True):
                if mri_file is None:
                    st.error("Please select an MRI file first.")
                else:
                    temp_path = None
                    try:
                        name = mri_file.name.lower()
                        suffix = ".nii.gz" if name.endswith(".nii.gz") else (
                            ".nii" if name.endswith(".nii") else ".zip"
                        )
                        temp_path = _save_uploaded(mri_file, suffix)
                        with st.spinner("Loading MRI and preserving image geometry..."):
                            volume, spacing_zyx, affine_lps, metadata = load_volume(temp_path)
                        st.session_state["vol"] = volume
                        st.session_state["spacing"] = spacing_zyx
                        st.session_state["affine"] = affine_lps
                        st.session_state["meta"] = metadata
                        st.session_state["mask"] = None
                        st.session_state["mesh"] = None
                        st.session_state["original_mesh"] = None
                        st.session_state["_mri_loaded_msg"] = True
                        st.rerun()
                    except Exception as exc:
                        st.error(f"MRI loading failed: {exc}")
                    finally:
                        if temp_path and os.path.exists(temp_path):
                            os.remove(temp_path)
            if st.session_state.pop("_mri_loaded_msg", False):
                st.success("MRI volume loaded successfully.")

    with col_mask:
        with st.container(border=True):
            section_header(
                "2. Segmentation Mask Upload",
                "Accepted formats: .nii or .nii.gz aligned to the loaded MRI volume",
            )
            if st.session_state.get("vol") is None:
                st.info("Load an MRI volume first before importing a segmentation mask.")
            mask_file = st.file_uploader(
                "Select segmentation mask (.nii or .nii.gz)",
                type=["nii", "gz"],
                key="pas_mask_upload",
            )
            if st.button("Load Segmentation Mask", use_container_width=True):
                volume = st.session_state.get("vol")
                if volume is None:
                    st.error("Load the MRI volume before the segmentation mask.")
                elif mask_file is None:
                    st.error("Please select a segmentation mask.")
                else:
                    temp_path = None
                    try:
                        name = mask_file.name.lower()
                        suffix = ".nii.gz" if name.endswith(".nii.gz") else ".nii"
                        temp_path = _save_uploaded(mask_file, suffix)
                        with st.spinner("Loading and checking segmentation geometry..."):
                            mask = load_mask(
                                temp_path,
                                volume.shape,
                                st.session_state.get("affine"),
                            )
                        st.session_state["mask"] = mask
                        st.session_state["mesh"] = None
                        st.session_state["original_mesh"] = None
                        st.session_state["_mask_loaded_msg"] = True
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Segmentation loading failed: {exc}")
                    finally:
                        if temp_path and os.path.exists(temp_path):
                            os.remove(temp_path)
            if st.session_state.pop("_mask_loaded_msg", False):
                st.success("Segmentation mask loaded and geometry verified.")

    volume = st.session_state.get("vol")
    if volume is not None:
        z, y, x = volume.shape
        spacing_zyx = st.session_state["spacing"]
        sz, sy, sx = spacing_zyx
        meta = st.session_state.get("meta", {})
        fmt = meta.get("format", "Unknown")

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        section_header(
            "Active MRI Study Specifications",
            "Verified voxel dimensions, physical spacing, and signal intensity bounds",
        )

        a, b, c, d = st.columns(4)
        a.metric("Width (X)", f"{x} vx")
        b.metric("Height (Y)", f"{y} vx")
        c.metric("Depth (Z)", f"{z} slices")
        d.metric("Source Format", fmt)

        sp_col, spec_col = st.columns([3, 2], gap="medium")
        with sp_col:
            with st.container(border=True):
                section_header("Physical Voxel Spacing (XYZ)")
                s1, s2, s3 = st.columns(3)
                s1.metric("X Spacing", f"{sx:.4f} mm")
                s2.metric("Y Spacing", f"{sy:.4f} mm")
                s3.metric("Z Spacing", f"{sz:.4f} mm")

        with spec_col:
            with st.container(border=True):
                section_header("Geometry & Signal Profile")
                vmin, vmax = float(np.min(volume)), float(np.max(volume))
                st.markdown(
                    (
                        f'<table class="pas-kv-table">'
                        f'<tr><td class="pas-kv-label">Internal Order (ZYX)</td><td class="pas-kv-val">{volume.shape}</td></tr>'
                        f'<tr><td class="pas-kv-label">Display Dimensions (XYZ)</td><td class="pas-kv-val">{(x, y, z)}</td></tr>'
                        f'<tr><td class="pas-kv-label">Intensity Range</td><td class="pas-kv-val">{vmin:.2f} .. {vmax:.2f}</td></tr>'
                        f'</table>'
                    ),
                    unsafe_allow_html=True,
                )

    mask = st.session_state.get("mask")
    if mask is not None:
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        section_header(
            "Segmentation Mask Telemetry",
            "Placental region-of-interest voxel occupancy",
        )
        fg = int(np.count_nonzero(mask))
        total = int(mask.size)
        pct = 100.0 * fg / max(total, 1)
        a, b, c = st.columns(3)
        a.metric("Foreground Voxels", f"{fg:,}")
        b.metric("Total Volume Voxels", f"{total:,}")
        c.metric("Mask Occupancy", f"{pct:.2f}%")
