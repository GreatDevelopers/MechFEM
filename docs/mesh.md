# Reusable deterministic mesh generation

The numerical geometry builders are independent of the GUI, loads and
material properties. `Mesh` carries read-only coordinate/connectivity arrays,
named boundary node indices and a JSON-compatible `as_dict()`. Indexing is
zero-based. Lengths are SI m. Meshes have no inferred material, load or
support constraints.

```python
from mechfem import line_mesh, rectangular_mesh, cylindrical_surface_mesh, folded_surface_mesh
m = rectangular_mesh(a=2, b=1, nx=4, ny=2)
print(m.nodes.shape, m.elements.shape)
print(m.as_dict())
```

Structured line, rectangular quadrilateral, cylindrical surface (periodic
connectivity without duplicate seam nodes), and folded two-panel mesh
(shared fold nodes) are supported. Plate/shell builders and line convergence
now reuse these geometry functions rather than maintaining parallel
connectivity code. Public Python builders allow up to 100,000 nodes; the
headless v1 interface limits output to 10,000. They are deterministic
geometry builders, not a general unstructured mesh generator, CAD importer,
adaptive mesh engine or mesh-quality guarantee. More complex geometry should
reuse licensed external mesh tools through explicit adapters in a future
tested extension.
