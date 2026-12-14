
import os
import trimesh


SUPPORTED_FORMATS = ["stl", "ply", "obj"]


def validate_export(mesh, file_format):
    """
    Validate a mesh before exporting.
    """

    if not isinstance(mesh, trimesh.Trimesh):
        raise TypeError("Input must be a trimesh.Trimesh object.")

    if mesh.is_empty:
        raise ValueError("Cannot export an empty mesh.")

    if len(mesh.vertices) == 0 or len(mesh.faces) == 0:
        raise ValueError("Mesh must contain vertices and faces.")

    if file_format is None:
        raise ValueError("File format must be specified.")

    file_format = file_format.lower().strip().lstrip(".")

    if file_format not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format: {file_format}. "
            f"Choose from {SUPPORTED_FORMATS}."
        )

    return file_format


def mesh_to_bytes(mesh, file_format="stl"):
    """
    Convert a 3D mesh into file bytes.

    Useful for Streamlit download buttons.
    """

    file_format = validate_export(mesh, file_format)

    exported_data = mesh.export(file_type=file_format)

    if isinstance(exported_data, str):
        exported_data = exported_data.encode("utf-8")

    return exported_data


def export_mesh(mesh, output_path, file_format=None):
    """
    Export a 3D mesh to STL, PLY or OBJ format.

    Parameters
    ----------
    mesh : trimesh.Trimesh
        Reconstructed or processed 3D mesh.

    output_path : str
        Destination file path.

    file_format : str, optional
        Export format. If omitted, inferred from file extension.

    Returns
    -------
    str
        Absolute path of the exported file.
    """

    if not output_path:
        raise ValueError("Output path cannot be empty.")

    if file_format is None:
        file_format = os.path.splitext(output_path)[1]

    file_format = validate_export(mesh, file_format)

    # Ensure the destination directory exists
    output_path = os.path.abspath(output_path)

    directory = os.path.dirname(output_path)

    os.makedirs(directory, exist_ok=True)

    # Export mesh
    exported_data = mesh_to_bytes(mesh, file_format)

    with open(output_path, "wb") as file:
        file.write(exported_data)

    # Verify exported file
    if not os.path.exists(output_path):
        raise RuntimeError("Exported file was not created.")

    if os.path.getsize(output_path) == 0:
        raise RuntimeError("Exported file is empty.")

    return output_path


def get_export_info(file_path):
    """
    Get information about an exported file.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"Exported file not found: {file_path}"
        )

    return {
        "file_name": os.path.basename(file_path),
        "file_path": os.path.abspath(file_path),
        "file_size_bytes": os.path.getsize(file_path),
        "file_size_kb": round(
            os.path.getsize(file_path) / 1024, 2
        ),
        "format": os.path.splitext(file_path)[1].lstrip(".").upper()
    }


# Convenient alias
save_mesh = export_mesh
