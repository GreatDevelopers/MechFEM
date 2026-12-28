# Development traceability and release gates

Version 1.1.0 implements a shared source architecture and local interfaces. The
following distinguishes shipped development features from continuing work.

| Recommendation | Implemented | Further work |
|---|---|---|
| Preserve community discussion | GitHub Discussions and Issues available; pinned welcome, issue templates and contributor guidance | Encourage Q&A and proposals, maintain triage |
| Roadmap | [Roadmap](../ROADMAP.md) and explicit release scope | Review priorities and update regularly |
| Modular architecture | Canonical Python core and shared composed UI; [23-action API](api.md), [CLI](cli.md), structured [mesh generation](mesh.md) | Expand independently verified capabilities and external geometry adapters |
| Cross-platform/PWA | Windows and Android native host adapters, Linux local browser/PWA and portable recipe | Broader device/distribution acceptance; no multi-user hosted service claimed |
| MCP | Optional read-only [local stdio adapter](mcp.md), actual SDK transport test | Client interoperability evaluations, no write tools |
| Reuse | NumPy, WebView technology, official MCP SDK; actual CalculiX and FreeCAD checks | Assess compatible components with documented licenses |
| Source duplication | 30 repeated Python files and 31 duplicate UI files consolidated; shared engine and generated mobile UI | Maintain parity and generated asset checks |
| Example inputs | Nine .mfem teaching examples and nine fixed verification cases | Extend documented benchmark coverage |
| Ecosystem study | [Documentation and issue-informed investigation](ecosystem-study.md) and [external benchmarks](../benchmarks/external/) | Code_Aster/Elmer execution and human usability studies |

## Candidate evidence

The 1.1.0rc1 source passed 563 Python, 44 JavaScript and 47 browser checks
(one optional screenshot-only test skipped). Actual Windows x64 WebView
self-tests, setup archive integrity and extracted portable binary passed.
Actual Android API 35 x86_64 (16 KB pages) and API 30 x86 (4 KB pages) emulator
instrumentation passed using isolated test-signed release builds; 180 direct
and nested 64-bit ELF library alignments were verified. ARM64/ARMv7 packages
were built but physical ARM runtime acceptance was not established.
Linux x86_64 portable CLI and PWA offline/reconnection checks passed in a
controlled environment. Candidate Python wheel and sdist were built and
the isolated wheel's CLI executed. Candidate tests are not proof that final
production-signed files or every platform configuration are accepted.

CalculiX and FreeCAD comparisons are narrow, reproducible checks, not
general equivalence or physical validation. Numerical analysis is educational
and research-oriented; it is not design certification.

## Release gates

Freeze the reviewed source, verify version metadata, CI, package integrity,
distribution acceptance, dependency notices and existing production signing
identities. Check published assets and their hashes. Retain prior stable
downloads until replacements are verified; do not overwrite signed Android
packages with test-signed or unsigned builds.

## Published 1.1.0 acceptance

All fourteen final CI checks and Windows, Linux and PyPI publication workflows passed. Both actual Android release-signed APKs were verified against the published SHA-256 digests; native instrumentation passed on API 35 x86_64 with 16 KB pages and API 30 x86 with 4 KB pages. The 180 direct/nested 64-bit ELF alignment checks passed. The one-time Android signing certificate change is documented in the [Android guide](../android/README.md). Physical ARM testing and professional design certification are not claimed.

The [repository hygiene audit](repository-hygiene.md) records zero duplicate tracked blobs and removal of redundant historical imagery from the main branch while preserving exact tagged copies.

The stable 1.1.0 desktop polish adds pill-shaped controls, translucent chrome and motion-scoped feedback; its browser test checks numerical state preservation, reduced-motion behavior, mobile isolation and opaque engineering diagrams.

The refined final desktop design passed 563 Python, 44 JavaScript and 47 live browser checks (one optional screenshot-only check skipped), including desktop geometry/state preservation, motion preferences, bilingual layout, five viewport sizes and mobile isolation.

Desktop motion refinement increases the scoped transition durations approximately 1.5× and adds snapshot-based split/full-width transitions with a synchronous fallback. A real Chromium test verifies both transitions finish, numerical state remains unchanged, Android isolation and disabled/reduced motion.

The same optional snapshot transition extends to user-clicked model and command panels; command execution and programmatic selection remain synchronous. Desktop dialogs use matching eased entrance motion. A focused 37-browser-check regression and 563 Python checks passed, including model panel persistence and all result layouts.
