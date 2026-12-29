# MechFEM for Android 1.1.1

The mobile edition of MechFEM, with local, offline model solving, bilingual interface, touch-friendly sketch and result views, searchable full-screen guidance, project files, on-device English OCR and Android print/PDF support. In the development source, Android consumes the canonical Python package in `src/mechfem` and composes its UI from the shared desktop source plus mobile overlays. Generated assets are not committed. The 1.1.0 release uses the consolidated build and is publicly available. Obtain release-signed APKs only from the official release page.

## Install

[Official Android 1.1.1 release](https://github.com/revengeramh/MechFEM/releases/tag/android-v1.1.1). Android 7.0+ (API 24), a maintained Android System WebView recommended.

- [Universal 64-bit APK](https://github.com/revengeramh/MechFEM/releases/download/android-v1.1.1/MechFEM-Android-1.1.1-universal64.apk): ARM64 and x86-64 (modern phones/tablets and compatible emulators).
- [Legacy 32-bit APK](https://github.com/revengeramh/MechFEM/releases/download/android-v1.1.1/MechFEM-Android-1.1.1-legacy32.apk): ARMv7 and x86 (older 32-bit devices).

These are equivalent-feature packages with the same application ID and the same release signing certificate introduced in 1.1.0. Choose the architecture supported by the device. Neither APK is distributed through Google Play at present. Keep Play Protect enabled; if an explicit harmful-app warning appears, stop installation and report it. Check the [release SHA-256 digests](https://github.com/revengeramh/MechFEM/releases/download/android-v1.1.1/SHA256SUMS.txt).

### One-time migration from 1.0.2 or older

The 1.1.0 certificate differs from previous releases. Android will not accept an in-place installation over an old signed version. First export every project (`.mfem`) and keep any imported font files. Uninstalling removes local drafts and preferences. Uninstall the previous app, install the matching 1.1.1 APK, and import the backups. The [1.0.2 release](https://github.com/revengeramh/MechFEM/releases/tag/android-v1.0.2) stays available. Subsequent official updates must use the 1.1.0 certificate.

Release certificate SHA-256: `52115fe4cb0d1117786568b5f36cb75422ab1b3e622c7bfe8c07437081987068`. Never commit signing keys or passwords.

Fonts: import your own licensed B Nazanin and Times New Roman TTF files from the in-app Fonts settings. Font files are not distributed. Windows installer updates and online vision are not supported on Android. The app has no INTERNET permission; explicit support links open external apps.

## Build from source

Requirements: JDK 17, Android SDK 35 + build tools 35.0.0, Gradle 8.10.2, Chaquopy 17.2.0. Install Python 3.13 for the 64-bit variant and Python 3.11 for the 32-bit variant. Set ANDROID_HOME / your SDK path, then from this directory:

```sh
gradle :app:assembleRelease
# Legacy devices:
gradle :app:assembleRelease -PmechfemLegacy=true
# Optional Python executable override:
gradle :app:assembleRelease -PmechfemPython=/absolute/path/to/python3.13
```

Gradle composes UI assets automatically via `composeAndroidAssets`. To generate the same files for host browser tests, run `python android/compose.py` from the repository root. Set `-PmechfemComposePython=/absolute/path/to/python` if the default host Python command is unavailable. The composed assets are written to `dist/Android/assets`; the mobile bridge and help overrides live under `android/ui`.

Builds are unsigned by default. Sign only with your own protected key; never commit credentials. The official distributed Android APKs are signed using the project's dedicated certificate. For modern and legacy variants the selected Python and NumPy versions differ (3.13/2.6.0 and 3.11/1.26.2); engineering code remains identical. Dependencies are downloaded from official repositories. Install debug builds only for development; debug packages cannot update the release app.

## Verification and scope

For 1.1.1, the reported touch-scroll defects are addressed with explicit vertical scroll chaining and horizontal table panning; rounded mobile controls, collision-aware labels and legacy WebView DOM fallbacks are included. Manual testing on an API 30 x86 emulator (WebView 83) verified swiping from numeric fields in both axes and calculation of load combinations on the release candidate. An API 35 x86_64 16 KB emulator installed the candidate and solved a simply supported beam; subsequent OS-service instability prevented completing the full native instrumentation run. The signed release packages are verified for archive content, ABI, certificate and 64-bit ELF alignment; physical ARM runtime and Google Play approval are not implied. The 1.1.0 certificate is retained.


For 1.1.0, 563 Python and 44 JavaScript checks passed, and both actual release-signed APKs passed native instrumentation (API 35 x86_64, 16 KB pages and API 30 x86, 4 KB pages). Archive, generated assets, ABIs, signature v2/v3 and 180 direct/nested 64-bit ELF load alignments were verified. Earlier 1.0.2: 439 upstream Python and 43 numerical Node tests passed. Mobile Chromium integration checked six display sizes, both languages, help and navigation, font import rendering, results and export, and used the real solver via a test bridge. An earlier candidate was tested on Honor 200 and the owner approved RC2. Native execution on all supported combinations has not been verified. APK signatures and archive/architecture checks are not Google approval. See [Validation](../VALIDATION.md) and [Theory](../docs/theory.md).

The solver is educational/research software, not a certified structural design tool. Use independent numerical verification, consistent units and applicable engineering standards before relying on a result.

Version 1.0.2 adds a pointwise longitudinal stress contour and a vertically accessible result workspace on phones and tablets, including landscape. The 1.1.0 APKs retain the application ID but use the new documented signing certificate.
