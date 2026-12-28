# Downloadable MechFEM project examples

These nine `.mfem` files are exact, versioned exports of the built-in planar teaching models in MechFEM 1.0.2. Open them with **Open** in the Windows or Android application, then **Solve**. They contain model inputs, not precomputed answers.

| Model | Input file |
|---|---|
| Simply supported beam, central point load | [simply-supported-point-load.mfem](simply-supported-point-load.mfem) |
| Cantilever, tip load | [cantilever-tip-load.mfem](cantilever-tip-load.mfem) |
| Simply supported beam, uniform distributed load | [simply-supported-uniform-load.mfem](simply-supported-uniform-load.mfem) |
| Simply supported beam, triangular distributed load | [simply-supported-triangular-load.mfem](simply-supported-triangular-load.mfem) |
| Two-span continuous beam | [two-span-continuous-beam.mfem](two-span-continuous-beam.mfem) |
| Overhanging beam with force and moment | [overhanging-beam.mfem](overhanging-beam.mfem) |
| Triangular truss | [triangular-truss.mfem](triangular-truss.mfem) |
| Bridge truss | [bridge-truss.mfem](bridge-truss.mfem) |
| Portal frame with lateral and distributed loads | [portal-frame.mfem](portal-frame.mfem) |

## File format (schema version 1)

UTF-8 JSON, top-level `schemaVersion: 1`, `kind`, `nodes`, `edges`, `section`.

- Nodes: `[x_m, y_m, support_code, Fx_kN, Fy_kN, M_kNm]`.
- Edges: `[start_node_index, end_node_index, q_start_kN_per_m, q_end_kN_per_m]`; indices start at zero. Positive distributed transverse loads act along the member's local negative y direction.
- Section: `[E_GPa, A_cm2, I_cm4, c_mm]`.
- Supports: 0 free, 1 pin (x and y), 2 vertical restraint, 3 fixed (x, y, rotation), 4 horizontal restraint.
- Positive global force points right/up and positive moment is counterclockwise. Trusses have no moment or distributed member load.

See the [user guide](../../docs/windows.md), [theory](../../docs/theory.md) and [validation](../../VALIDATION.md) for assumptions and comparisons. These examples are for education and numerical verification, not certified structural design.
