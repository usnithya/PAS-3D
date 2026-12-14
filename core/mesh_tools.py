
import trimesh
import numpy as np
from trimesh.smoothing import filter_taubin


def validate_mesh(mesh):
    """Check mesh geometry and calculate measurements."""

    if mesh is None or mesh.is_empty:
        return {
            "valid": False,
            "vertices": 0,
            "faces": 0,
            "surface_area_mm2": 0,
            "volume_ml": None,
            "watertight": False,
            "winding_consistent": False,
            "is_empty": True
        }

    watertight = bool(mesh.is_watertight)

    return {
        "valid": True,
        "vertices": len(mesh.vertices),
        "faces": len(mesh.faces),
        "surface_area_mm2": float(mesh.area),
        "volume_ml": (
            float(abs(mesh.volume) / 1000)
            if watertight else None
        ),
        "watertight": watertight,
        "winding_consistent": bool(mesh.is_winding_consistent),
        "is_empty": False
    }


def smooth_mesh(mesh, iterations=10, lamb=0.5, nu=0.53):
    """
    Smooth mesh using Taubin smoothing.

    Taubin smoothing reduces surface irregularities while
    helping to preserve the overall shape.
    """

    if mesh is None or mesh.is_empty:
        raise ValueError("Cannot smooth an empty mesh.")

    result = mesh.copy()

    iterations = max(1, int(iterations))

    filter_taubin(
        result,
        lamb=float(lamb),
        nu=float(nu),
        iterations=iterations
    )

    return result


def decimate_mesh(mesh, target_faces=None, reduction=0.5):
    """Reduce the number of mesh faces."""

    if mesh is None or mesh.is_empty:
        raise ValueError("Cannot decimate an empty mesh.")

    result = mesh.copy()

    reduction = float(np.clip(reduction, 0.0, 0.95))

    if target_faces is None:
        target_faces = int(
            len(result.faces) * (1.0 - reduction)
        )

    target_faces = max(4, min(int(target_faces), len(result.faces)))

    if target_faces < len(result.faces):
        result = result.simplify_quadric_decimation(
            face_count=target_faces
        )

    return result


def reduce_noise(mesh, min_component_faces=10):
    """Remove small disconnected mesh components."""

    if mesh is None or mesh.is_empty:
        raise ValueError("Cannot process an empty mesh.")

    result = mesh.copy()

    components = result.split(only_watertight=False)

    if not components:
        return result

    min_component_faces = max(1, int(min_component_faces))

    valid_components = [
        component
        for component in components
        if len(component.faces) >= min_component_faces
    ]

    if not valid_components:
        # Keep the largest component rather than returning an empty mesh.
        valid_components = [
            max(components, key=lambda component: len(component.faces))
        ]

    return trimesh.util.concatenate(valid_components)


def process_mesh(
    mesh,
    smoothing_iterations=5,
    reduction=0.3,
    min_component_faces=10
):
    """Perform noise reduction, smoothing and decimation."""

    if mesh is None or mesh.is_empty:
        raise ValueError("Cannot optimize an empty mesh.")

    result = reduce_noise(
        mesh,
        min_component_faces=min_component_faces
    )

    if smoothing_iterations > 0:
        result = smooth_mesh(
            result,
            iterations=smoothing_iterations
        )

    if reduction > 0:
        result = decimate_mesh(
            result,
            reduction=reduction
        )

    return result
