
import streamlit as st
import numpy as np
import nibabel as nib
import pydicom
import zipfile
import tempfile
import os
import shutil


# ============================================================
# PAS-3D UPLOAD PAGE THEME
# ============================================================

def upload_style():

    st.markdown(
        """
        <style>
        .upload-title {
            color: #60A5FA !important;
            font-size: 28px;
            font-weight: 750;
            margin-bottom: 5px;
        }

        .upload-subtitle {
            color: #9BAEC8 !important;
            font-size: 14px;
            margin-bottom: 20px;
        }

        .upload-card {
            background: #111D32;
            border: 1px solid #263D5F;
            border-radius: 12px;
            padding: 18px;
            margin-bottom: 15px;
        }

        .upload-card-title {
            color: #60A5FA !important;
            font-size: 17px;
            font-weight: 700;
            margin-bottom: 10px;
        }

        .upload-info {
            color: #B8C7DC !important;
            font-size: 13px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# 1. LOAD NIFTI MRI
# ============================================================

def load_nifti(uploaded_file):

    temp_path = None

    try:

        suffix = (
            ".nii.gz"
            if uploaded_file.name.lower().endswith(".nii.gz")
            else ".nii"
        )

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_file:

            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name

        image = nib.load(temp_path)

        volume = image.get_fdata(dtype=np.float32)

        # Keep the original NIfTI affine.
        # It maps XYZ voxel coordinates to world coordinates.
        affine = np.asarray(
            image.affine,
            dtype=np.float64
        )

        header = image.header

        if volume.ndim == 4:
            volume = volume[:, :, :, 0]

        if volume.ndim != 3:
            raise ValueError(
                "The MRI file must contain a 3D volume."
            )

        # Convert NIfTI XYZ array to application ZYX order.
        volume = np.transpose(
            volume,
            (2, 1, 0)
        )

        original_spacing = header.get_zooms()[:3]

        spacing = (
            float(original_spacing[2]),
            float(original_spacing[1]),
            float(original_spacing[0])
        )

        metadata = {
            "filename": uploaded_file.name,
            "format": "NIfTI",
            "dimensions": volume.shape,
            "spacing": spacing,
            "datatype": str(header.get_data_dtype()),
            "affine": affine
        }

        print("\n========== NIFTI LOADING DEBUG ==========")
        print("Volume shape ZYX:", volume.shape)
        print("Spacing ZYX:", spacing)
        print("Original affine:")
        print(affine)
        print("=========================================")

        return volume, spacing, affine, metadata

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# ============================================================
# 2. LOAD DICOM SERIES
# ============================================================

def load_dicom(files):

    datasets = []

    for uploaded_file in files:

        try:

            dataset = pydicom.dcmread(
                uploaded_file,
                force=True
            )

            if hasattr(dataset, "PixelData"):
                datasets.append(dataset)

        except Exception:
            continue

    if not datasets:
        raise ValueError(
            "No valid DICOM image files were found."
        )

    first = datasets[0]

    if hasattr(first, "ImagePositionPatient"):

        datasets.sort(
            key=lambda ds: float(
                ds.ImagePositionPatient[2]
            )
            if hasattr(ds, "ImagePositionPatient")
            else 0.0
        )

    elif hasattr(first, "InstanceNumber"):

        datasets.sort(
            key=lambda ds: int(ds.InstanceNumber)
        )

    volume = np.stack(
        [ds.pixel_array for ds in datasets],
        axis=0
    )

    volume = volume.astype(np.float32)

    if hasattr(first, "RescaleSlope"):

        slope = float(first.RescaleSlope)

        intercept = float(
            getattr(first, "RescaleIntercept", 0)
        )

        volume = volume * slope + intercept

    pixel_spacing = getattr(
        first,
        "PixelSpacing",
        [1.0, 1.0]
    )

    spacing_y = float(pixel_spacing[0])
    spacing_x = float(pixel_spacing[1])

    if len(datasets) > 1:

        positions = [
            float(ds.ImagePositionPatient[2])
            for ds in datasets
            if hasattr(ds, "ImagePositionPatient")
        ]

        if len(positions) > 1:

            spacing_z = float(
                np.median(
                    np.abs(np.diff(positions))
                )
            )

        else:

            spacing_z = float(
                getattr(first, "SliceThickness", 1.0)
            )

    else:

        spacing_z = float(
            getattr(first, "SliceThickness", 1.0)
        )

    spacing = (
        spacing_z,
        spacing_y,
        spacing_x
    )

    affine = None

    metadata = {
        "filename": "DICOM Series",
        "format": "DICOM",
        "dimensions": volume.shape,
        "spacing": spacing,
        "number_of_slices": len(datasets),
        "patient_id": str(
            getattr(first, "PatientID", "Not available")
        ),
        "modality": str(
            getattr(first, "Modality", "Not available")
        )
    }

    print("\n========== DICOM LOADING DEBUG ==========")
    print("Volume shape ZYX:", volume.shape)
    print("Spacing ZYX:", spacing)
    print("Number of slices:", len(datasets))
    print("=========================================")

    return volume, spacing, affine, metadata


# ============================================================
# 3. LOAD ZIP DICOM SERIES
# ============================================================

def load_dicom_zip(uploaded_file):

    temp_dir = tempfile.mkdtemp()

    try:

        zip_path = os.path.join(
            temp_dir,
            os.path.basename(uploaded_file.name)
        )

        with open(zip_path, "wb") as file:
            file.write(uploaded_file.getvalue())

        with zipfile.ZipFile(zip_path, "r") as archive:

            for member in archive.infolist():

                if member.is_dir():
                    continue

                destination = os.path.realpath(
                    os.path.join(
                        temp_dir,
                        member.filename
                    )
                )

                if not destination.startswith(
                    os.path.realpath(temp_dir) + os.sep
                ):
                    continue

                archive.extract(member, temp_dir)

        dicom_paths = []

        for root, _, filenames in os.walk(temp_dir):

            for filename in filenames:

                if filename.lower().endswith(".zip"):
                    continue

                dicom_paths.append(
                    os.path.join(root, filename)
                )

        volume, spacing, affine, metadata = load_dicom(
            dicom_paths
        )

        metadata["filename"] = uploaded_file.name
        metadata["format"] = "DICOM ZIP"

        return volume, spacing, affine, metadata

    finally:

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )


# ============================================================
# 4. LOAD SEGMENTATION MASK
# ============================================================

def load_mask(uploaded_file, expected_shape):

    temp_path = None

    try:

        suffix = (
            ".nii.gz"
            if uploaded_file.name.lower().endswith(".nii.gz")
            else ".nii"
        )

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_file:

            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name

        image = nib.load(temp_path)

        mask = image.get_fdata(dtype=np.float32)

        if mask.ndim == 4:
            mask = mask[:, :, :, 0]

        if mask.ndim != 3:
            raise ValueError(
                "Segmentation must be a 3D mask."
            )

        # Convert mask from XYZ to ZYX.
        mask = np.transpose(
            mask,
            (2, 1, 0)
        )

        mask = (mask > 0).astype(np.uint8)

        if mask.shape != expected_shape:

            raise ValueError(
                f"MRI dimensions {expected_shape} and "
                f"mask dimensions {mask.shape} do not match."
            )

        print("\n========== MASK LOADING DEBUG ==========")
        print("Mask shape ZYX:", mask.shape)
        print("Foreground voxels:", np.count_nonzero(mask))
        print("========================================")

        return mask

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# ============================================================
# 5. MAIN UPLOAD PAGE
# ============================================================

def render():

    upload_style()

    st.markdown(
        """
        <div class="upload-title">
            MRI Data Upload
        </div>

        <div class="upload-subtitle">
            Upload MRI volumes and segmentation masks
            for PAS-3D visualization and reconstruction.
        </div>
        """,
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # MRI UPLOAD
    # --------------------------------------------------------

    st.markdown(
        '<div class="upload-card">',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="upload-card-title">'
        '01 | MRI Volume'
        '</div>',
        unsafe_allow_html=True
    )

    mri_file = st.file_uploader(
        "Upload MRI file",
        type=["nii", "gz", "dcm", "zip"],
        help="Supported formats: NIfTI, DICOM and DICOM ZIP.",
        key="pas_mri_upload"
    )

    st.markdown(
        '<p class="upload-info">'
        'Supported formats: .nii, .nii.gz, .dcm, .zip'
        '</p>',
        unsafe_allow_html=True
    )

    st.markdown("</div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # SEGMENTATION UPLOAD
    # --------------------------------------------------------

    st.markdown(
        '<div class="upload-card">',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="upload-card-title">'
        '02 | Segmentation Mask'
        '</div>',
        unsafe_allow_html=True
    )

    mask_file = st.file_uploader(
        "Upload segmentation mask",
        type=["nii", "gz"],
        help="Upload a NIfTI segmentation mask.",
        key="pas_mask_upload"
    )

    st.markdown(
        '<p class="upload-info">'
        'Supported format: .nii or .nii.gz'
        '</p>',
        unsafe_allow_html=True
    )

    st.markdown("</div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # LOAD MRI BUTTON
    # --------------------------------------------------------

    if st.button(
        "Load MRI Data",
        use_container_width=True,
        type="primary"
    ):

        if mri_file is None:

            st.error("Please select an MRI file first.")
            return

        try:

            with st.spinner("Loading MRI volume..."):

                filename = mri_file.name.lower()

                if filename.endswith((".nii", ".nii.gz")):

                    volume, spacing, affine, metadata = load_nifti(
                        mri_file
                    )

                elif filename.endswith(".zip"):

                    volume, spacing, affine, metadata = load_dicom_zip(
                        mri_file
                    )

                elif filename.endswith(".dcm"):

                    volume, spacing, affine, metadata = load_dicom(
                        [mri_file]
                    )

                    st.warning(
                        "A single DICOM file may contain only one slice. "
                        "For a complete MRI volume, upload the entire "
                        "DICOM series as a ZIP file."
                    )

                else:

                    st.error("Unsupported MRI file format.")
                    return

                if not np.all(np.isfinite(volume)):

                    raise ValueError(
                        "MRI contains invalid intensity values."
                    )

                # Store MRI information.
                st.session_state["vol"] = volume
                st.session_state["spacing"] = spacing
                st.session_state["affine"] = affine
                st.session_state["meta"] = metadata

                # Clear old segmentation and mesh.
                st.session_state["mask"] = None
                st.session_state["mesh"] = None
                st.session_state["original_mesh"] = None

                st.success("MRI volume loaded successfully.")

        except Exception as error:

            st.error(
                f"MRI loading failed: {error}"
            )

            return

    # --------------------------------------------------------
    # LOAD SEGMENTATION BUTTON
    # --------------------------------------------------------

    if mask_file is not None:

        if st.button(
            "Load Segmentation Mask",
            use_container_width=True
        ):

            volume = st.session_state.get("vol")

            if volume is None:

                st.error(
                    "Please load the MRI volume before the segmentation mask."
                )

            else:

                try:

                    with st.spinner("Loading segmentation mask..."):

                        mask = load_mask(
                            mask_file,
                            volume.shape
                        )

                        st.session_state["mask"] = mask

                        # Clear old mesh when mask changes.
                        st.session_state["mesh"] = None
                        st.session_state["original_mesh"] = None

                        st.success(
                            "Segmentation mask loaded successfully."
                        )

                except Exception as error:

                    st.error(
                        f"Segmentation loading failed: {error}"
                    )

    # --------------------------------------------------------
    # LOADED MRI INFORMATION
    # --------------------------------------------------------

    volume = st.session_state.get("vol")

    if volume is not None:

        st.divider()

        st.markdown("### MRI Volume Information")

        metadata = st.session_state.get("meta", {})

        spacing = st.session_state.get(
            "spacing",
            (1.0, 1.0, 1.0)
        )

        depth, height, width = volume.shape

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Width",
            f"{width} voxels"
        )

        col2.metric(
            "Height",
            f"{height} voxels"
        )

        col3.metric(
            "Depth",
            f"{depth} slices"
        )

        col4.metric(
            "Format",
            metadata.get("format", "Unknown")
        )

        st.markdown("### Voxel Spacing")

        sx, sy, sz = st.columns(3)

        sx.metric(
            "X Spacing",
            f"{spacing[2]:.3f} mm"
        )

        sy.metric(
            "Y Spacing",
            f"{spacing[1]:.3f} mm"
        )

        sz.metric(
            "Z Spacing",
            f"{spacing[0]:.3f} mm"
        )

        st.markdown("### Intensity Information")

        st.write(
            f"Minimum intensity: {np.min(volume):.2f}"
        )

        st.write(
            f"Maximum intensity: {np.max(volume):.2f}"
        )

        st.write(
            f"Mean intensity: {np.mean(volume):.2f}"
        )

    # --------------------------------------------------------
    # SEGMENTATION INFORMATION
    # --------------------------------------------------------

    mask = st.session_state.get("mask")

    if mask is not None:

        st.divider()

        st.markdown("### Segmentation Information")

        foreground_voxels = int(
            np.count_nonzero(mask)
        )

        total_voxels = int(mask.size)

        percentage = (
            foreground_voxels / total_voxels * 100
            if total_voxels > 0
            else 0
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Foreground Voxels",
            f"{foreground_voxels:,}"
        )

        c2.metric(
            "Total Voxels",
            f"{total_voxels:,}"
        )

        c3.metric(
            "Mask Percentage",
            f"{percentage:.2f}%"
        )

    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    st.divider()

    st.caption(
        "PAS-3D | MRI Data Management | Research Prototype"
    )
