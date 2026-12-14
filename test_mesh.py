
from core.reconstruction import reconstruct_mesh
from core.mesh_tools import (
    smooth_mesh,
    decimate_mesh,
    reduce_noise,
    validate_mesh,
    process_mesh
)

import numpy as np

# Create a synthetic spherical mask
z, y, x = np.indices((64, 64, 64))

mask = (
    (x - 32) ** 2
    + (y - 32) ** 2
    + (z - 32) ** 2
) <= 15 ** 2

spacing = (2.0, 1.0, 1.0)

# Reconstruct original mesh
mesh = reconstruct_mesh(mask, spacing)

print("\nORIGINAL MESH")
print(validate_mesh(mesh))

# Test smoothing
smoothed = smooth_mesh(mesh, iterations=5)

print("\nSMOOTHED MESH")
print(validate_mesh(smoothed))

# Test decimation
simplified = decimate_mesh(mesh, reduction=0.3)

print("\nDECIMATED MESH")
print(validate_mesh(simplified))

# Test noise reduction
cleaned = reduce_noise(mesh)

print("\nNOISE REDUCED MESH")
print(validate_mesh(cleaned))

# Test complete processing
processed = process_mesh(mesh)

print("\nFINAL PROCESSED MESH")
print(validate_mesh(processed))

# Export processed mesh
processed.export("processed_mesh.stl")

print("\nSUCCESS: Mesh tools tested successfully!")
