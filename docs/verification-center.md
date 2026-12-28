# Engineering Verification Center

MechFEM 1.1.0 includes a bilingual live verification panel under
**Learn & Help → Verification center**. It does not change the open project.
Choose an example and run it or run the entire suite. Download the corresponding
versioned .mfem geometry and the JSON report (which contains models, formulas,
units, computed values, tolerances, statuses and unrun cases).

The reference values are defined in the pure-Python verification_cases module
using elementary closed-form mechanics, not fitted to a solver. The same
catalogue is embedded at composition time for the JavaScript UI. Both engines
run live on the preset models; the Python host deliberately bypasses its result
cache for these checks. The browser only computes its own supported metrics.
The Python CLI uses the same canonical catalogue, without the UI:

```sh
python -m mechfem verify
python -m mechfem verify --case cantilever-tip
```

Exit 0 = all supported Python checks passed; 1 = at least one failure or solver
error; 2 = invalid command/case. Unsupported metrics are counted separately.

| Case | Independent reference |
|---|---|
| Cantilever, end force | Equilibrium, PL³/(3EI), Mc/I |
| Simply supported, central force | P/2, PL³/(48EI) |
| Simply supported, uniform load | wL/2, 5wL⁴/(384EI) |
| Cantilever, triangular load | wL/2, wL²/3, 11wL⁴/(120EI) |
| Cantilever, end moment | Reaction moment, ML²/(2EI), ML/EI |
| Axial bar | P, PL/(EA) |
| Triangular truss | Method of joints, 3-4-5 geometry |
| Unloaded cantilever | Stable zero-load solution |
| Cantilever fundamental mode | Euler–Bernoulli continuum β₁=1.875104068711961, eight elements |

Displacement and support moment signs follow global coordinates: +x right,
+y upward, +counterclockwise. Axial force is positive in tension. Input follows
studio units (m, kN, GPa, cm², cm⁴, mm); reported metrics explicitly use kN,
kN·m, mm, rad, MPa or Hz. The Python static project API currently provides
nodal displacement, reaction and member axial force; outer-fiber stress is
evaluated only by the UI. The built-in JS planar engine does not solve modal
frequency; the Python modal bridge does.

For scalar reference r and computed c, pass when
|c-r| ≤ atol + rtol |r|. Static checks use relative tolerance 1e-7 and absolute
tolerance 1e-8 in the displayed unit; the first cantilever modal check uses
relative tolerance 0.001 (0.1%) to allow spatial discretization error. Relative
error is undefined for zero references. These operational tolerances are
explicit and not general uncertainty bounds. Unsupported, unavailable, not run,
calculation error, and failed checks are all distinct from passed checks.

The suite is intentionally small. It is not physical validation, a proof of
general accuracy, certification, or a substitute for independent engineering
judgment. Advanced plates/shells, dynamics under forced loads, nonlinear
analysis, 3D, material failure and other features need separate benchmark
coverage. All references are elementary mechanics; only public elementary mechanics references are used.

## Development evidence

The actual Linux browser test returned 56 passing metric/engine combinations,
zero failures or errors, and two explicitly unsupported combinations.
The regression suite ran 515 Python tests, 45 JavaScript tests and 45
headless browser tests (605 automated tests). This includes desktop and mobile
composed UI regression, and local Linux transport. Windows and Android native
builds and emulator tests are documented separately. The development wheel was
built and installed; the installed CLI returned 28 passed Python metrics,
zero failures/errors and one unsupported metric. See the accompanying logs and
live JSON report; counts describe this test run, not certification.
