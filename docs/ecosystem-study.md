# Ecosystem study and next research targets (2026-12-28)

This desk study identifies design ideas and concrete test opportunities. It
does not benchmark other solvers, establish that a reported bug is still
present, or claim that MechFEM is more accurate or more capable. External
software was not run in this stage. No external code has been copied.

| Project | Evidence from its own documentation | Direction for MechFEM |
|---|---|---|
| [FreeCAD FEM](https://www.freecad.org/news/getting-started-with-fem/) and [meshing documentation](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/FEM_Mesh.md) | CAD-oriented analysis workbench uses dedicated mesh and solver tools. | Keep an easy line-model workflow; later add mesh-import adapters and clear element/DOF labels rather than build a general CAD kernel. |
| [CalculiX](https://www.calculix.de/) | Structural finite element solver supporting linear/nonlinear analysis and an Abaqus-style textual input format. | Use existing INP exchange as a starting point for controlled independent comparisons; only claim compatible subsets tested against a pinned solver. |
| [Code_Aster](https://code-aster.org/en/product/main) | EDF structural mechanics solver with mature regression/verification process and Python-based extensibility. | Adopt a traceable model/reference/result/tolerance record per release; expand verification progressively, especially nonlinear and modal cases. |
| [Elmer](https://docs.csc.fi/apps/elmer/) | Multiphysics FEM package with documented input-file and parallel solver workflows. | Avoid inventing an entire multiphysics solver; consider external interoperability only after documented structural scope, units and licensing are established. |
| [Stabileo](https://stabileo.com/en/) and [reliability](https://stabileo.com/en/reliability/) | Browser-local structural analysis with published checking methodology, limitations and safety-advisory process (its own description). | Continue transparent benchmark evidence and capability boundaries; distinguish browser and native engines; publish version-specific notices after review. |

## Issue-informed acceptance tests (not claims about current defects)

- [CalculiX issue 124](https://github.com/Dhondtguido/CalculiX/issues/124)
  discusses beam orientations and rotational/moment constraints. Add a rotated,
  translated and node-reversed frame benchmark, compare local/global reaction
  directions and strain energy, and require consistent sign transformations.
- [FreeCAD issue 31076](https://github.com/FreeCAD/FreeCAD/issues/31076)
  discusses a check-only workflow and a solver adapter. Maintain distinct
  schema validation, stability/solvability checks and analysis success.
  An invalid or unsupported model must never show a solved indicator.
- [Elmer issue 979](https://github.com/ElmerCSC/elmerfem/issues/979)
  concerns a discrepancy between a documented keyword and parser behavior.
  Keep a versioned schema and test examples through the actual API and UI;
  reject unknown metadata or report its explicit unsupported status.
- [CalculiX community issue policy](https://github.com/Dhondtguido/CalculiX/issues/158)
  separates discussions from confirmed defects. Organize MechFEM usage
  questions and proposals in Discussions, reproducible bugs in Issues, and
  publish minimal synthetic examples instead of confidential models.

## Product positioning and learning hypothesis

MechFEM should not compete immediately with the full feature breadth of
mature open-source or commercial FEM suites. The initial hypothesis is an
accessible, bilingual, local-first structural mechanics teaching and research
interface: direct sketch-to-result workflow, readable internal-force diagrams,
transparent Mohr circle and equilibrium, explicit validation boundaries and
downloadable reproducible models. User studies and actual comparisons are
needed to test accessibility and workflow benefits; do not make unsupported
market-wide superiority or uniqueness claims.

Next evidence work:

1. Pin versions of external solvers, document installation and license terms,
   and independently run simple common beam/truss/frame cases with exact inputs.
2. Expand verification centre coverage to plate/shell convergence, dynamics
   and nonlinear path checks using independently derived/published references.
3. Assess measured time and completion/error rates for the same beginner tasks
   across named tools, with transparent protocol and consent if human tests.
4. Evaluate compatible reusable libraries for meshing/import before integration.
   Check source license and distribution obligations; do not copy AGPL/GPL
   code into MIT source without appropriate license review.
5. Keep optional AI/MCP interfaces separate, read-only by default, explicitly
   authorized for changes. No AI-generated numerical results.

## Executed evidence (subsequent to the desk study)

[Independent benchmark files and raw outputs](../benchmarks/external/)
record actual CalculiX 2.20 triangle and C3D8I solid cantilever results,
plus real FreeCAD 1.0.0 geometry and mesh object checks. The triangle
displacements agree at print precision; the finest tested solid continuum
tip displacement differs from the Euler–Bernoulli beam by 0.136%, with
reactions agreeing. These are narrow, reproducible checks, not a claim
of general equivalence, a converged continuum stress result, or a usability
study. Existing software is used independently with documented interfaces
and no external source code copied. Code_Aster and Elmer have been studied
from their documentation but not executed; human usability studies and
wider multiphysics comparisons remain longer-term research, not release claims.
