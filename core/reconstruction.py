
import numpy as np
import trimesh
from skimage.measure import marching_cubes


def reconstruct_mesh(
    mask,
    spacing,
    affine=None,
    level=0.5,
    step_size=1
):
    """
    Convert a 3D binary segmentation mask into a triangular mesh.

    Parameters
    ----------
    mask : numpy.ndarray
        3D Boolean or binary mask in (Z, Y, X) order.

    spacing : tuple
        Voxel spacing in (Z, Y, X) order, in millimetres.

    affine : numpy.ndarray, optional
        4x4 affine matrix mapping (X, Y, Z) voxel coordinates
        to physical coordinates.

    level : float
        Marching Cubes threshold. Default is 0.5.

    step_size : int
        Sampling step for Marching Cubes. Default is 1.

    Returns
    -------
    trimesh.Trimesh
        Reconstructed 3D surface mesh in physical millimetres.
    """

    # 1. Convert input into NumPy array
    mask = np.asarray(mask)

    # 2. Validate mask dimensions
    if mask.ndim != 3:
        raise ValueError("Segmentation mask must be a 3D array.")

    if mask.size == 0:
        raise ValueError("Segmentation mask is empty.")

    if not np.isfinite(mask).all():
        raise ValueError("Segmentation mask contains NaN or infinity.")

    # 3. Validate binary segmentation
    unique_values = np.unique(mask)

    if not np.isin(unique_values, [0, 1, False, True]).all():
        raise ValueError("Mask must contain only binary values 0 and 1.")

    mask = mask.astype(bool)

    if not np.any(mask):
        raise ValueError("Mask contains no segmented foreground voxels.")

    # 4. Validate voxel spacing
    spacing = np.asarray(spacing, dtype=np.float64)

    if spacing.shape != (3,):
        raise ValueError("Spacing must contain three values (Z, Y, X).")

    if not np.isfinite(spacing).all() or np.any(spacing <= 0):
        raise ValueError("Voxel spacing must be finite and positive.")

    if not isinstance(step_size, (int, np.integer)) or step_size < 1:
        raise ValueError("step_size must be a positive integer.")

    if not 0 < level < 1:
        raise ValueError("For a binary mask, level must be between 0 and 1.")

    # 5. Validate affine if provided
    if affine is not None:
        affine = np.asarray(affine, dtype=np.float64)

        if affine.shape != (4, 4):
            raise ValueError("Affine must be a 4x4 matrix.")

        if not np.isfinite(affine).all():
            raise ValueError("Affine contains invalid values.")

        if not np.allclose(affine[3], [0, 0, 0, 1]):
            raise ValueError("Invalid affine homogeneous coordinate row.")

        if abs(np.linalg.det(affine[:3, :3])) < 1e-12:
            raise ValueError("Affine transformation is singular.")

    # 6. Pad mask to close surfaces touching image boundaries
    padded_mask = np.pad(
        mask.astype(np.uint8),
        pad_width=1,
        mode="constant",
        constant_values=0
    )

    # 7. Apply Marching Cubes in voxel coordinates (Z, Y, X)
    vertices_zyx, faces, normals, values = marching_cubes(
        padded_mask,
        level=level,
        spacing=(1.0, 1.0, 1.0),
        step_size=int(step_size),
        allow_degenerate=False
    )

    # 8. Remove padding offset
    vertices_zyx -= 1.0

    # 9. Convert Z,Y,X coordinates into X,Y,Z
    vertices_xyz = vertices_zyx[:, [2, 1, 0]]

    # 10. Convert voxel coordinates into physical coordinates
    if affine is not None:
        homogeneous = np.column_stack([
            vertices_xyz,
            np.ones(len(vertices_xyz))
        ])

        physical_vertices = (
            homogeneous @ affine.T
        )[:, :3]

    else:
        spacing_xyz = spacing[[2, 1, 0]]

        physical_vertices = vertices_xyz * spacing_xyz

    # 11. Create triangular surface mesh
    mesh = trimesh.Trimesh(
        vertices=physical_vertices,
        faces=faces,
        process=True
    )

    if len(mesh.vertices) == 0 or len(mesh.faces) == 0:
        raise ValueError("Marching Cubes did not produce a valid surface.")

    # 12. Fix face winding and normals
    trimesh.repair.fix_winding(mesh)
    trimesh.repair.fix_normals(mesh, multibody=True)

    # 13. Validate generated mesh
    if not np.isfinite(mesh.vertices).all():
        raise ValueError("Generated mesh contains invalid vertices.")

    if mesh.is_watertight and mesh.volume < 0:
        mesh.invert()

    return mesh


# Convenient alias for other project modules
mask_to_mesh = reconstruct_mesh
