# MechFEM development roadmap

This is a living roadmap, not a release schedule. Version 1.1.0 establishes the shared cross-platform architecture. Changes require review and numerical regression tests before publication.

## 1. Community and reproducibility

- [x] GitHub Discussions and Issues are enabled on the public repository (confirmed in repository metadata on 2026-12-28).
- [x] Organize Discussions around usage questions, design proposals and community feedback; keep reproducible defects and concrete work items in Issues. The [welcome discussion](https://github.com/revengeramh/MechFEM/discussions/5) is pinned in General.
- [x] Add reusable bug/feature report templates and nine versioned `.mfem` example files to the project.
- [ ] Assign issue ownership, priorities and acceptance tests; review contributor documentation.
- [x] Publish this roadmap and versioned release notes; keep them current as an ongoing maintenance responsibility.

## 2. One source of truth for platform components

Baseline audit (1.0.2 main, commit `992a41f`): 30 identical Python-package files, 31 identical Windows/Android UI assets, one identical engine adapter and one license copy. Generated data, language HTML and intentional mobile differences need separate treatment. See [the source consolidation audit](docs/source-consolidation.md). The 63 identical file pairs represent 729,963 bytes of redundant tracked content, not equivalent download savings.

- [x] Version 1.1.0 uses `src/mechfem` as the canonical Python package with native adapters retained.
- [x] Version 1.1.0 composes all Android UI assets reproducibly; verified 44 files against the public 1.0.2 baseline.
- [x] Windows WebView and Android 32/64 emulator smoke tests passed on 1.1.0rc1. The [stable Windows 1.1.0 release](https://github.com/revengeramh/MechFEM/releases/tag/windows-v1.1.0) passed fresh-runner installer and portable acceptance. The [signed Android 1.1.0 release](https://github.com/revengeramh/MechFEM/releases/tag/android-v1.1.0) passed both native emulator tests; a one-time migration is required because the signing certificate changed.
- [x] Share the JSON bridge and generate the Android UI from the existing desktop composer; retain platform adapters and OCR behavior.
- [x] Add source/asset consistency and [repository hygiene checks](docs/repository-hygiene.md), documented build versions, and native Windows/Android acceptance gates. Preserve the 1.1.0 Android signing identity and `.mfem` compatibility.
- [ ] Continue broader physical-device acceptance and automated signed-release infrastructure.

## 3. Modular API and CLI

- [ ] Define documented project schema, units, and capability boundaries for shared inputs and output; support versioned migration with explicit validation.
- [x] Versioned loopback project validation/solve API for the supported planar subset, backed by the existing Python project solver; document boundaries.
- [x] [Versioned 23-action API](docs/api.md) with schema, units, strict bounds, existing numerical solvers and supported advanced analysis/export.
- [x] Add an initial headless CLI for supported planar project validation and static nodal results, with JSON output, exit codes and regression tests.
- [x] Extend CLI to supported advanced analyses; add four independent [structured mesh builders](docs/mesh.md). PyPI 1.1.0 packaging and publication checks passed; platform-specific acceptance remains separate.
- [ ] Preserve independent Python/JavaScript numerical parity as a cross-check; do not silently replace either solver or remove existing interfaces.

## 4. Linux and web app

- [x] Linux source-based local browser host implemented and tested with the shared UI and Python bridge; see [Linux source host](docs/linux.md).
- [x] Linux x86_64 portable local browser host built with bundled Python/NumPy; verified extracted archive and CLI. See [portable package](docs/linux-portable.md).
- [x] Publish the [1.1.0 Linux x86_64 portable release](https://github.com/revengeramh/MechFEM/releases/tag/linux-v1.1.0) after extraction, CLI and browser acceptance checks.
- [ ] Native desktop toolkit integration and broader Linux distribution testing remain future gates.
- [x] Local PWA shell, manifest, icons, versioned static asset cache and live offline/reconnect checks; see [local web and API](docs/local-web.md).
- [ ] Evaluate wider OS installability, performance/accessibility and optional hosted architecture separately; no public service exposed.
- [ ] Test cross-platform input/output and GUI workflows, including unsupported features and data privacy. Release only supported platforms, with clearly labeled limitations.

## 5. Research and intelligent interfaces

See [design research and verification priorities](docs/stabileo-study.md) for ideas informed by Stabileo.

- [x] Initial official-documentation and issue-informed [ecosystem study](docs/ecosystem-study.md); prioritize interoperability, verification and explicit errors.
- [x] Execute version-pinned CalculiX and FreeCAD [checks](benchmarks/external/). User studies and broader solver comparisons remain research targets.
- [x] Bilingual Verification Center: nine fixed analytical cases, live Python/JavaScript checks, per-quantity errors and tolerances, downloadable .mfem and JSON evidence. See [verification center](docs/verification-center.md).
- [ ] Expand coverage with independently sourced benchmarks for plates, shells, dynamics and nonlinear analyses; publish only after review.
- [ ] Extend the benchmark corpus and independent references; record numerical tolerances, solver limitations and reproducible input data.
- [ ] Improve the discoverability of educational calculations and keep the learning workflow distinct from advanced controls.
- [x] Optional local read-only [MCP stdio adapter](docs/mcp.md) tested against real official SDK client. No file writes, hosting or AI provider included.

**Release gates:** reproducible builds, test evidence, engineering sign and unit checks, migration compatibility, native acceptance for claimed platforms, updated docs, privacy/security review, owner approval. Do not use the software as a certified design tool.

See [development traceability and release gates](docs/development-checklist.md) for all feedback items and pending acceptance.
