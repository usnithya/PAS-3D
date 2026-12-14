
import numpy as np

from core.reconstruction import reconstruct_mesh
from core.export import export_mesh, get_export_info

# Create synthetic spherical mask
z, y, x = np.indices((64, 64, 64))

mask = (
    (x - 32) ** 2
    + (y - 32) ** 2
    + (z - 32) ** 2
) <= 15 ** 2

spacing = (2.0, 1.0, 1.0)

# Generate 3D mesh
mesh = reconstruct_mesh(mask, spacing)

print("3D MESH EXPORT TEST")

# Export in different formats
formats = ["stl", "ply", "obj"]

for file_format in formats:

    output_path = f"test_model.{file_format}"

    exported_path = export_mesh(
        mesh,
        output_path,
        file_format
    )

    print("\nExport successful:")
    print(get_export_info(exported_path))

print("\nSUCCESS: All export formats tested!")
