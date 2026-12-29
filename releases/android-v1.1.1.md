# MechFEM 1.1.1 — Android

- Vertical native touch scrolling from table cells and numeric inputs; horizontal
  panning of wide tables; compact rounded result navigation.
- Short, collision-aware normal-stress labels with a shared MPa scale and
  left-to-right mathematical text; unchanged solver and project format.
- Older WebView support for DOM operations and plain project cloning.
- Same release certificate as 1.1.0; the version code increases to 11102.
  Back up projects and fonts before upgrading. Users of 1.0.2 or earlier must
  follow the one-time signing migration in the Android guide.

Universal64: ARM64/x86_64. Legacy32: ARMv7/x86. Android 7.0+ with an updated
System WebView recommended. No INTERNET permission; GitHub distribution only.

Verification: browser/touch regression suite and numerical tests, manual
vertical and horizontal table swipes and combination calculation on API 30
WebView 83, installation and a solved beam on API 35 x86_64 16 KB emulator.
System instability interrupted further 64-bit native instrumentation; physical
ARM device and Google Play validation are not claimed. The release binaries
are signed, architecture/asset verified and 64-bit ELF alignment checked.
