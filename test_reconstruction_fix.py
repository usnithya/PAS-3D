
import numpy as np

from core.reconstruction import reconstruct_mesh
from core.mesh_tools import validate_mesh, process_mesh


# Create a synthetic 3D ellipsoid mask
z, y, x = np.ogrid[-30:31, -40:41, -40:41]

mask = (
    (x / 25) ** 2 +
    (y / 30) ** 2 +
    (z / 18) ** 2
) <= 1

spacing = (1.5, 1.0, 1.0)

print("Original mask shape:", mask.shape)

# Reconstruct 3D mesh
mesh = reconstruct_mesh(
    mask=mask,
    spacing=spacing,
    array_order="ZYX"
)

print("\nOriginal mesh:")
print(validate_mesh(mesh))

# Optimize mesh
optimized = process_mesh(
    mesh,
    smoothing_iterations=5,
    reduction=0.3
)

print("\nOptimized mesh:")
print(validate_mesh(optimized))

# Export test model
optimized.export("pas3d_test_reconstruction.stl")

print("\nTest STL generated successfully.")
