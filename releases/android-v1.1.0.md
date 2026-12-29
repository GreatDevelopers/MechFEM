# MechFEM 1.1.0 · Android

The consolidated source generates the touch-optimized shared bilingual UI
and uses the canonical numerical core. New verification cases and examples
are available; no Internet permission is required for analysis. Universal64
targets ARM64/x86_64 and legacy32 targets ARMv7/x86 on Android 7.0+.
**One-time migration:** the 1.1.0 APKs use a new certificate; existing 1.0.2 or older installations cannot update in place. Export all `.mfem` files and preserve fonts, then uninstall the old app, install the appropriate new APK and import the backups. Uninstalling removes recovery drafts and preferences. Both signed packages passed v2/v3 signature checks and native emulator acceptance. Physical ARM and Play Store acceptance are not implied. See the [Android guide](../android/README.md) and [official release](https://github.com/revengeramh/MechFEM/releases/tag/android-v1.1.0).
