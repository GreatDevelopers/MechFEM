# Independent numerical checks

Executed using CalculiX 2.20 and FreeCAD 1.0.0. The independent solver
decks were authored separately from MechFEM; no external solver code is
copied or bundled. Run CalculiX from its own distribution and FreeCAD from
a separately licensed installation.

```sh
cd benchmarks/external
ccx -i triangle
for n in 10 20 40; do python solid_beam.py "$n" "beam$n.inp"; ccx -i "beam$n"; done
python compare.py .
# Alternatively compare retained actual text outputs:
python compare.py evidence
# With FreeCAD's Python environment:
python freecad_geometry.py
```

The triangle uses SI N/m/Pa, T3D2 members, three nodes, E 200 GPa,
area 100 mm² and downward 10 kN at the apex. All in-plane nodal
displacements agreed to the recorded print precision (max absolute
difference 1.8814e-11 m); both vertical reactions were 5 kN.

The separate continuum cantilever uses N/mm/MPa, C3D8I elements,
100 × 10 × 10 mm, E=210000 MPa, nu=0.3, full face clamp and a 200 N
transverse end-face resultant with consistent bilinear weights.
With 2 × 2 cross-section subdivisions and 10/20/40 along length, the
traction-weighted tip displacement is -0.374836775/-0.378786525/
-0.380435750 mm. MechFEM Euler–Bernoulli beam gives -0.380952381 mm;
finest difference 0.13562%, reactions agree to printed precision.
This compares two different physical models, not identical finite
elements; the solid mesh is not demonstrated to be fully converged
and local stresses are not compared. No universal accuracy claim follows.
The actual FreeCAD geometry volume and independent FEM mesh object verified
10000 mm³, 369 nodes and 160 volumes; FreeCAD is not a second solved reference.
Retained `evidence/` contains the solver text output, logs, comparison JSON
and FreeCAD output. Check official documentation/licenses when installing
external components; no binaries are distributed here.
