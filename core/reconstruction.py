
import numpy as np
import trimesh
from skimage.measure import marching_cubes


def reconstruct_mesh(
    mask,
    spacing,
    affine=None,
    level=0.5,
    step_size=1,
    array_order="ZYX"
):
    """
    Convert a 3D binary segmentation mask into a physical 3D mesh.

    Parameters
    ----------
    mask : numpy.ndarray
        3D binary segmentation mask.

    spacing : tuple
        Voxel spacing in the same order as the mask axes.
        For ZYX: (Z, Y, X)
        For XYZ: (X, Y, Z)

    affine : numpy.ndarray, optional
        4x4 affine mapping original XYZ voxel coordinates
        to physical coordinates.

    level : float
        Marching Cubes threshold.

    step_size : int
        Marching Cubes sampling step.

    array_order : str
        "XYZ" for raw NiBabel arrays.
        "ZYX" for arrays transposed into ZYX order.

    Returns
    -------
    trimesh.Trimesh
        3D mesh in physical coordinates.
    """

    # 1. Convert mask to NumPy array
    mask = np.asarray(mask)

    if mask.ndim != 3:
        raise ValueError("Mask must be a 3D array.")

    if mask.size == 0:
        raise ValueError("Mask is empty.")

    if not np.isfinite(mask).all():
        raise ValueError("Mask contains NaN or infinity.")

    # 2. Validate array order
    array_order = array_order.upper()

    if array_order not in ("XYZ", "ZYX"):
        raise ValueError("array_order must be XYZ or ZYX.")

    # 3. Validate binary mask
    unique_values = np.unique(mask)

    if not np.isin(unique_values, [0, 1, False, True]).all():
        raise ValueError(
            "Mask must contain only 0 and 1. "
            "Select the required segmentation label first."
        )

    mask = mask.astype(bool)

    if not np.any(mask):
        raise ValueError("No foreground voxels found in mask.")

    # 4. Validate spacing
    spacing = np.asarray(spacing, dtype=np.float64)

    if spacing.shape != (3,):
        raise ValueError("Spacing must contain exactly 3 values.")

    if not np.isfinite(spacing).all() or np.any(spacing <= 0):
        raise ValueError("Spacing must be positive and finite.")

    if not isinstance(step_size, (int, np.integer)) or step_size < 1:
        raise ValueError("step_size must be a positive integer.")

    if not 0 < level < 1:
        raise ValueError("Binary mask level must be between 0 and 1.")

    # 5. Validate affine
    if affine is not None:
        affine = np.asarray(affine, dtype=np.float64)

        if affine.shape != (4, 4):
            raise ValueError("Affine must have shape (4, 4).")

        if not np.isfinite(affine).all():
            raise ValueError("Affine contains invalid values.")

        if not np.allclose(affine[3], [0, 0, 0, 1]):
            raise ValueError("Invalid affine homogeneous row.")

        if abs(np.linalg.det(affine[:3, :3])) < 1e-12:
            raise ValueError("Affine matrix is singular.")

    # 6. Pad mask to close boundary surfaces
    padded_mask = np.pad(
        mask.astype(np.uint8),
        pad_width=1,
        mode="constant",
        constant_values=0
    )

    # 7. Marching Cubes in mask-axis coordinates
    vertices, faces, normals, values = marching_cubes(
        padded_mask,
        level=level,
        spacing=(1.0, 1.0, 1.0),
        step_size=int(step_size),
        allow_degenerate=False
    )

    # 8. Remove padding offset
    vertices -= 1.0

    # 9. Convert array coordinates into original XYZ voxel coordinates
    if array_order == "ZYX":
        vertices_xyz = vertices[:, [2, 1, 0]]
        spacing_xyz = spacing[[2, 1, 0]]
    else:
        vertices_xyz = vertices
        spacing_xyz = spacing

    # 10. Convert voxel coordinates to physical coordinates
    if affine is not None:

        homogeneous = np.column_stack([
            vertices_xyz,
            np.ones(len(vertices_xyz))
        ])

        physical_vertices = (
            homogeneous @ affine.T
        )[:, :3]

    else:
        physical_vertices = vertices_xyz * spacing_xyz

    # 11. Generate mesh
    mesh = trimesh.Trimesh(
        vertices=physical_vertices,
        faces=faces,
        process=True
    )

    if mesh.is_empty:
        raise ValueError("Marching Cubes generated an empty mesh.")

    if not np.isfinite(mesh.vertices).all():
        raise ValueError("Mesh contains invalid coordinates.")

    # 12. Repair mesh orientation and normals
    trimesh.repair.fix_winding(mesh)
    trimesh.repair.fix_normals(mesh, multibody=True)

    if mesh.is_watertight and mesh.volume < 0:
        mesh.invert()

    # 13. Print reconstruction information
    print("\n========== PAS-3D RECONSTRUCTION ==========")
    print("Input shape:", mask.shape)
    print("Array order:", array_order)
    print("Spacing:", spacing)
    print("Foreground voxels:", np.count_nonzero(mask))
    print("Vertices:", len(mesh.vertices))
    print("Faces:", len(mesh.faces))
    print("Watertight:", mesh.is_watertight)
    print("Mesh bounds:", mesh.bounds)
    print("===========================================\n")

    return mesh


# Convenient alias
mask_to_mesh = reconstruct_mesh
