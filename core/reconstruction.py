import numpy as np
import trimesh
from skimage.measure import marching_cubes


def reconstruct_mesh(
    mask,
    spacing,
    affine=None,
    level=0.5,
    step_size=1,
    array_order="ZYX",
):
    """
    Build a mesh from a binary mask.

    Input mask is normally ZYX. `spacing` follows the same array order.
    `affine`, when supplied, maps XYZ voxel indices to LPS physical coordinates.
    """
    mask = np.asarray(mask)
    if mask.ndim != 3 or mask.size == 0:
        raise ValueError("Mask must be a non-empty 3D array.")
    if not np.isfinite(mask).all():
        raise ValueError("Mask contains NaN or infinity.")
    if not np.isin(np.unique(mask), [0, 1, False, True]).all():
        raise ValueError("Mask must be binary (0 and 1).")
    mask = mask.astype(bool)
    if not mask.any():
        raise ValueError("Mask contains no foreground voxels.")

    order = array_order.upper()
    if order not in ("ZYX", "XYZ"):
        raise ValueError("array_order must be 'ZYX' or 'XYZ'.")

    spacing = np.asarray(spacing, dtype=np.float64)
    if spacing.shape != (3,) or not np.isfinite(spacing).all() or np.any(spacing <= 0):
        raise ValueError("Spacing must contain three positive finite values.")
    if not isinstance(step_size, (int, np.integer)) or step_size < 1:
        raise ValueError("step_size must be a positive integer.")
    if not 0 < level < 1:
        raise ValueError("level must be between 0 and 1.")

    if affine is not None:
        affine = np.asarray(affine, dtype=np.float64)
        if affine.shape != (4, 4) or not np.isfinite(affine).all():
            raise ValueError("Affine must be a finite 4x4 matrix.")
        if not np.allclose(affine[3], [0, 0, 0, 1]):
            raise ValueError("Invalid affine homogeneous row.")
        if abs(np.linalg.det(affine[:3, :3])) < 1e-12:
            raise ValueError("Affine is singular.")

    padded = np.pad(mask.astype(np.uint8), 1, mode="constant")
    vertices, faces, _, _ = marching_cubes(
        padded, level=level, spacing=(1.0, 1.0, 1.0),
        step_size=int(step_size), allow_degenerate=False
    )
    vertices -= 1.0  # remove one-voxel padding

    if order == "ZYX":
        vertices_xyz = vertices[:, [2, 1, 0]]
        spacing_xyz = spacing[::-1]
    else:
        vertices_xyz = vertices
        spacing_xyz = spacing

    if affine is not None:
        homogeneous = np.column_stack((vertices_xyz, np.ones(len(vertices_xyz))))
        physical_vertices = (homogeneous @ affine.T)[:, :3]
    else:
        physical_vertices = vertices_xyz * spacing_xyz

    mesh = trimesh.Trimesh(
        vertices=physical_vertices, faces=faces, process=True
    )
    if mesh.is_empty or not np.isfinite(mesh.vertices).all():
        raise ValueError("Mesh generation produced invalid geometry.")

    trimesh.repair.fix_winding(mesh)
    trimesh.repair.fix_normals(mesh, multibody=True)
    if mesh.is_watertight and mesh.volume < 0:
        mesh.invert()

    dimensions_xyz = mask.shape[::-1] if order == "ZYX" else mask.shape
    spacing_xyz_display = spacing[::-1] if order == "ZYX" else spacing
    print("\\n========== PAS-3D RECONSTRUCTION ==========")
    print("Input dimensions XYZ:", dimensions_xyz)
    print("Voxel spacing XYZ (mm):", spacing_xyz_display)
    print("Internal array order:", order)
    print("Mesh bounds (physical XYZ/LPS):\\n", mesh.bounds)
    print("Vertices:", len(mesh.vertices), "Faces:", len(mesh.faces))
    print("Watertight:", mesh.is_watertight)
    print("===========================================\\n")
    return mesh


mask_to_mesh = reconstruct_mesh
