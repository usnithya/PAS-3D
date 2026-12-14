
import numpy as np


def get_slice(volume, view="axial", slice_index=None):
    """Extract a 2D slice from a 3D volume stored as (Z, Y, X)."""

    volume = np.asarray(volume)

    if volume.ndim != 3:
        raise ValueError("Input volume must be 3D")

    z, y, x = volume.shape

    if view == "axial":
        slice_index = z // 2 if slice_index is None else slice_index
        if not 0 <= slice_index < z:
            raise IndexError("Axial slice index out of range")
        return volume[slice_index, :, :]

    elif view == "coronal":
        slice_index = y // 2 if slice_index is None else slice_index
        if not 0 <= slice_index < y:
            raise IndexError("Coronal slice index out of range")
        return volume[:, slice_index, :]

    elif view == "sagittal":
        slice_index = x // 2 if slice_index is None else slice_index
        if not 0 <= slice_index < x:
            raise IndexError("Sagittal slice index out of range")
        return volume[:, :, slice_index]

    raise ValueError("Invalid view. Choose axial, coronal, or sagittal.")


def get_slice_count(volume, view="axial"):
    """Return the number of available slices."""

    if np.asarray(volume).ndim != 3:
        raise ValueError("Input volume must be 3D")

    z, y, x = volume.shape

    counts = {
        "axial": z,
        "coronal": y,
        "sagittal": x
    }

    if view not in counts:
        raise ValueError("Invalid view")

    return counts[view]


def normalize_slice(image):
    """Normalize a 2D image to 0–1."""

    image = np.asarray(image, dtype=np.float32)

    if image.ndim != 2:
        raise ValueError("Input image must be 2D")

    image = np.nan_to_num(image)

    min_value = np.min(image)
    max_value = np.max(image)

    if max_value == min_value:
        return np.zeros_like(image)

    return (image - min_value) / (max_value - min_value)


def get_mask_slice(mask, view="axial", slice_index=None):
    """Extract the corresponding binary mask slice."""

    mask_slice = get_slice(mask, view, slice_index)

    return (mask_slice > 0).astype(np.uint8)


def create_overlay(image_slice, mask_slice):
    """Display segmentation in green over the MRI."""

    image_slice = normalize_slice(image_slice)
    mask_slice = np.asarray(mask_slice) > 0

    if image_slice.shape != mask_slice.shape:
        raise ValueError("Image and mask dimensions do not match")

    rgb = np.stack([image_slice] * 3, axis=-1)

    # Green segmentation overlay
    green = np.array([0.0, 1.0, 0.0])

    rgb[mask_slice] = (
        0.45 * rgb[mask_slice] +
        0.55 * green
    )

    return np.clip(rgb, 0.0, 1.0)
