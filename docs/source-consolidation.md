# Cross-platform source consolidation audit

Baseline: public MechFEM 1.0.2 main commit `992a41f6829b5de9c069a57d1e9fc70fcd519cc2` (checked 2026-12-28). The audit compares Git blob identity, not only filenames.

| Identical pair type | Count |
|---|---:|
| `src/mechfem` and `android/app/src/main/python/mechfem` | 30 |
| `windows` and `android/app/src/main/assets/ui` | 31 |
| JSON bridge engine (`windows/engine.py` and Android `engine.py`) | 1 |
| MIT license copy | 1 |
| Total | 63 |

Redundant tracked content: 729,963 bytes. Git already deduplicates identical blobs, so this is not a prediction of repository or APK download size savings. The primary benefit is maintainability.

The platform-specific differences are real: the Android appearance label, OCR error message, and mobile Help opening behavior differ from desktop. Android also adds a native/mobile bridge, mobile CSS and JS, modified composed HTML, and mobile-specific Help content. The composed catalog and unit data and version script match the desktop composer output exactly. Do not remove these platform differences or assume all generated output is redundant.

## Migration order and development status

1. **Canonical core for mobile.** The authoritative Python package is `src/mechfem`. Chaquopy 17.2 supports [additional Python source directories](https://www.chaquo.com/chaquopy/doc/current/android.html#source-code) using its `sourceSets` configuration. Stage an Android build using `src` as an additional Python source directory, preserve `mobile_engine.py` and the JSON bridge while validating that no duplicate filenames remain. Remove the mirrored 30 package files only in that migration candidate; build both 64- and 32-bit variants, compare package contents and solve known cases on-device before merging. Existing 1.0.2 downloads must remain unchanged.
2. **Shared JSON bridge.** Move reusable numerical request handlers and bounded cache into a platform-independent module, preserving the Windows worker command and Android adapter entry point. Keep network/OCR access and native device integrations separate. Compare the same modal, static, transient, import/export requests and errors on both hosts.
3. **Common web asset build.** Make the existing composer produce shared UI resources; generate Android assets using explicit mobile overrides and adapters instead of hand-editing a second copy. Test both languages, narrow screens, scrolling, saved project compatibility, offline Help, report generation and native host capabilities.
4. **Build gates.** Test an isolated checkout on a CI runner, verify the Linux/headless path separately and keep the signed Android release identity stable. A desktop or mobile version must not be announced based solely on a source-tree diff or host-side tests.

## Source consolidation in 1.1.0

The Python package mirrors, duplicate engine implementation and tracked Android generated assets have been removed from the shared source. The existing Windows bridge is a thin worker with the platform-specific vision handler; the Android adapter has an explicit local-action allowlist and uses the same shared numerical code. `android/compose.py` uses the original desktop composer and narrowly scoped mobile overrides to generate assets. The three mobile-only assets live in `android/ui`; mobile Help content is stored as topic overrides rather than a full duplicate. Desktop and Android build paths use the same source while preserving their native hosts.

The original and generated Android asset trees matched byte-for-byte across all 44 files (the 43 UI files and the MIT license). The 30 baseline Python package files were unchanged before removing their mirror. Host regression tests verify both wrappers emit identical results for 12 supported actions, including errors and the Android vision restriction. Local release builds assemble both 64-bit and legacy 32-bit APKs and verify generated assets, canonical Python modules and ABI sets. CI composes the Android interface for browser regression, while the actual APKs are tested on isolated Android emulators. Packaging checks alone are not a native runtime test.

**Published 1.1.0:** Windows installer/portable acceptance, Linux portable/PWA and both release-signed Android emulator tests passed. Android required an explicitly documented one-time certificate migration; the prior signed 1.0.2 artifacts remain available. No physical ARM acceptance or Google Play certification is claimed. The [repository hygiene audit](repository-hygiene.md) confirmed zero exact duplicate tracked file groups after consolidation.
