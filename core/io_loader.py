import os
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import SimpleITK as sitk


NIFTI_EXTS = (".nii", ".nii.gz")


def _affine_lps(image):
    """Map XYZ voxel indices to LPS physical coordinates."""
    spacing_xyz = np.asarray(image.GetSpacing(), dtype=np.float64)
    direction = np.asarray(image.GetDirection(), dtype=np.float64).reshape(3, 3)

    affine = np.eye(4, dtype=np.float64)
    affine[:3, :3] = direction @ np.diag(spacing_xyz)
    affine[:3, 3] = np.asarray(image.GetOrigin(), dtype=np.float64)
    return affine


def _read_image(image, source, image_format, **extra):
    if image.GetDimension() != 3:
        raise ValueError(f"Expected a 3D image, got {image.GetDimension()}D.")

    volume_zyx = sitk.GetArrayFromImage(image).astype(np.float32)

    if volume_zyx.ndim != 3 or volume_zyx.size == 0:
        raise ValueError("Loaded image is empty or is not 3D.")
    if not np.isfinite(volume_zyx).all():
        raise ValueError("Image contains NaN or infinite values.")

    sx, sy, sz = map(float, image.GetSpacing())
    spacing_zyx = (sz, sy, sx)
    affine = _affine_lps(image)

    metadata = {
        "source": str(source),
        "format": image_format,
        "dimensions_zyx": tuple(volume_zyx.shape),
        "dimensions_xyz": tuple(volume_zyx.shape[::-1]),
        "spacing_zyx": spacing_zyx,
        "spacing_xyz": (sx, sy, sz),
        "origin_lps": tuple(image.GetOrigin()),
        "direction": tuple(image.GetDirection()),
        "affine_lps": affine,
        **extra,
    }
    return volume_zyx, spacing_zyx, affine, metadata


def _find_dicom_series(folder):
    found = []
    for root, _, _ in os.walk(folder):
        try:
            ids = sitk.ImageSeriesReader.GetGDCMSeriesIDs(root)
            if ids:
                for series_id in ids:
                    files = sitk.ImageSeriesReader.GetGDCMSeriesFileNames(root, series_id)
                    if files:
                        found.append((root, series_id, files))
        except Exception:
            continue
    return found


def _read_dicom_folder(folder):
    series = _find_dicom_series(folder)
    if not series:
        raise ValueError("No valid DICOM series found.")
    if len(series) > 1:
        raise ValueError(
            f"Found {len(series)} DICOM series. Upload a ZIP containing only the required series."
        )

    root, series_id, files = series[0]
    reader = sitk.ImageSeriesReader()
    reader.SetFileNames(files)
    image = reader.Execute()
    return _read_image(
        image, root, "DICOM",
        series_id=str(series_id),
        number_of_files=len(files),
    )


def _extract_zip_safely(zip_path, destination):
    destination = Path(destination).resolve()
    with zipfile.ZipFile(zip_path, "r") as archive:
        for member in archive.infolist():
            if not member.filename:
                continue
            target = (destination / member.filename).resolve()
            if not target.is_relative_to(destination):
                raise ValueError(f"Unsafe ZIP entry: {member.filename}")
            mode = member.external_attr >> 16
            if (mode & 0o170000) == 0o120000:
                raise ValueError(f"ZIP symbolic links are not allowed: {member.filename}")
        archive.extractall(destination)


def load_volume(path):
    """Load one NIfTI file, DICOM folder, or DICOM ZIP. Returns ZYX array and LPS affine."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Input does not exist: {path}")

    if path.is_dir():
        return _read_dicom_folder(path)

    lower = path.name.lower()
    if lower.endswith(NIFTI_EXTS):
        image = sitk.ReadImage(str(path))
        return _read_image(image, path.name, "NIfTI")

    if lower.endswith(".zip"):
        with tempfile.TemporaryDirectory() as tmp:
            _extract_zip_safely(path, tmp)
            return _read_dicom_folder(tmp)

    raise ValueError(f"Unsupported input format: {path.name}")


def load_mask(path, expected_shape, reference_affine=None):
    """Load a NIfTI mask in ZYX order and check its geometry against the MRI."""
    image = sitk.ReadImage(str(path))
    if image.GetDimension() != 3:
        raise ValueError("Segmentation mask must be a 3D image.")

    mask = sitk.GetArrayFromImage(image)
    if mask.ndim != 3:
        raise ValueError("Segmentation mask must be 3D.")
    if tuple(mask.shape) != tuple(expected_shape):
        raise ValueError(
            f"MRI shape {tuple(expected_shape)} does not match mask shape {tuple(mask.shape)}."
        )

    mask_affine = _affine_lps(image)
    if reference_affine is not None and not np.allclose(
        mask_affine, np.asarray(reference_affine), atol=1e-3, rtol=1e-5
    ):
        raise ValueError(
            "MRI and mask dimensions match, but their physical geometry differs "
            "(origin, spacing, or direction). They must be aligned/resampled before use."
        )

    mask = (mask > 0).astype(np.uint8)
    if not np.any(mask):
        raise ValueError("Segmentation mask contains no foreground voxels.")
    return mask
