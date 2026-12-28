# Design research: lessons from Stabileo

Reviewed 2026-12-28: [product website](https://stabileo.com/en/), [source repository](https://github.com/lambdaclass/stabileo), [research catalogue](https://stabileo.com/en/research/) and [reliability statement](https://stabileo.com/en/reliability/). These are the project's own descriptions; this review did not independently verify every solver claim or execute its benchmarks.

## Product and architecture observations

Stabileo offers browser-based structural modeling and analysis, using a Rust/WebAssembly engine on the user's machine. Its Basic and PRO workspaces distinguish simpler frame/truss analysis from more complex finite-element modeling. It presents example models and numerical benchmark pages with references, comparison data and limitations. Its teaching and AI features include proposed designs and explanatory workflows; some modules are described as under development, so they should not be assumed production-ready. It is an AGPL-3.0 project, distinct from MechFEM's MIT-licensed codebase.

## Adaptable ideas for MechFEM

| Priority | Proposal | Acceptance criteria |
|---|---|---|
| P0 | A reproducible Verification Center | Each record identifies the model, units and assumptions; links a downloadable `.mfem` or script, independent reference, obtained result, discrepancy and tolerance; shows failures and unsupported modes honestly. |
| P0 | Single web workspace and offline operation | Reuse MechFEM's existing shared solver API and UI; establish versioned project handling, offline cache and deterministic test cases before claiming PWA functionality. Do not default to server-side transmission of engineering files. |
| P1 | Make numerical explanations easier to discover | Show DOF selection, stiffness matrix/assembly, sign convention, equilibrium residual and a traceable result table for supported cases. Distinguish equilibrium checks from proof of correctness. |
| P1 | Clear learning and advanced modes | Present beginner workflows separately from advanced controls, without removing existing engineering features. Preserve bilingual access and responsive layouts. |
| P1 | Visible validation and issue history | Publish reproducible discrepancy reports and regression tests; generate measured test counts from actual runs, not hand-maintained marketing claims. |
| P2 | Interoperability and optional MCP | Extend import/export with independently validated schemas. AI can propose model inputs; only deterministic solvers compute results. Require explicit user review for proposed changes, bound execution and prevent unconsented data transmission. |

## Strategic position

MechFEM should not attempt to duplicate a large structural design suite feature-for-feature. A more defensible focus is approachable educational mechanics, transparent reproducible verification, bilingual English/Persian workflows and cross-platform offline use. Use public references and independently reproducible examples in the verification portal. Any borrowed implementation must undergo separate licensing and technical review; this proposal contains **no copied Stabileo code, media or proprietary data**.
