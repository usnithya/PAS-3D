
import numpy as np
from core.reconstruction import reconstruct_mesh

print("3D RECONSTRUCTION TEST")

# Create a synthetic spherical binary mask
z, y, x = np.indices((64, 64, 64))

center = 32
radius = 15

mask = (
    (x - center) ** 2
    + (y - center) ** 2
    + (z - center) ** 2
) <= radius ** 2

# Voxel spacing in Z, Y, X order (mm)
spacing = (2.0, 1.0, 1.0)

# Reconstruct mesh
mesh = reconstruct_mesh(mask, spacing)

# Display results
print("Vertices:", len(mesh.vertices))
print("Faces:", len(mesh.faces))
print("Mesh bounds:", mesh.bounds)
print("Mesh area:", mesh.area, "mm²")
print("Mesh volume:", mesh.volume / 1000, "mL")
print("Watertight:", mesh.is_watertight)
print("Winding consistent:", mesh.is_winding_consistent)

# Export STL
mesh.export("test_sphere.stl")

print("SUCCESS: STL mesh generated!")
