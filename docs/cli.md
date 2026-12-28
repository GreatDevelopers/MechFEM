# Headless planar project API and CLI (1.1.0)

The initial CLI reads the same simple planar `.mfem` inputs as the Windows and Android sketch tools. It calls the existing Python finite element solvers and can be used without a GUI. The CLI is available in the published MechFEM 1.1.0 package; it was not included in 1.0.2.

## Install the released package

```sh
python -m pip install mechfem==1.1.0
# Alternatively, install from a development checkout: python -m pip install -e .
python -m mechfem validate examples/projects/cantilever-tip-load.mfem
python -m mechfem solve examples/projects/cantilever-tip-load.mfem
# Once installed, the `mechfem` console entry point is equivalent:
mechfem solve examples/projects/cantilever-tip-load.mfem > results.json
```

Commands return exit code 0 on success and 2 for invalid inputs or numerical failure. Successful output is JSON on stdout; diagnostics go to stderr. Validation checks the supported input schema, not structural stability. `solve` applies a scaled stiffness eigenvalue guard to reject unstable or strongly ill-conditioned models. That guard is not identical to the interactive solver's Cholesky pivot check.

## Python API

```python
from mechfem.project import load_project, solve_project

model = load_project("examples/projects/cantilever-tip-load.mfem")
result = solve_project(model)
print(result["displacements"])
print(result["reactions"])
```

Inputs are in the sketch project's engineering units; results are in SI. Rows of `displacements` and `reactions` correspond to node order; components are identified by `displacementComponents` and `reactionComponents`. Member axial forces are in N, positive in tension, in edge order. `fixedDofs` lists restrained zero-based DOF indices. The `reactions` array includes numerical residuals at free DOFs, which should be near zero. No result file is written automatically; stdout can be redirected as above.

**Supported:** version 1 and legacy unversioned planar beam, truss, and frame files containing only `kind`, `nodes`, `edges`, `section` and optional `schemaVersion`. Distributed transverse loads can vary linearly on beam/frame elements. Maximum 100 nodes, 300 members and 2 MB input.

**Not supported initially:** 3D geometry, drafting constraints or other extra fields, nonlinear/dynamic analyses, member stress or displacement contours, or interpolated maxima. Unknown fields and versions are rejected explicitly, never silently dropped. Use the existing GUI or Python solver API for the separately documented advanced features. Do not rely on this preview for certified engineering decisions.

The test suite includes three analytical beam cases and Python/JavaScript result comparisons for all nine built-in project files. Check [theory](theory.md), [validation](../VALIDATION.md) and [input file examples](../examples/projects/).

## Versioned analysis extension

The original `validate` and `solve` commands remain the planar compatibility
interface. New `capabilities` and `analyze <request.json>` expose 23 documented
headless operations including supported spatial, modal, nonlinear and surface
analysis via the [versioned API](api.md). The optional `mcp` command starts a
local stdio adapter; see [MCP guide](mcp.md). These additions are available in the 1.1.0 source and Python package.
