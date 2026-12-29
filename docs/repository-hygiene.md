# Repository hygiene and release traceability

Audit of public main at `2f7b2f3` (after 1.1.0 source publication): 338 tracked files, 6,071,964 uncompressed bytes, zero SHA-256-identical file groups, and zero whitespace-normalized duplicate groups across Python, JavaScript, CSS, HTML, Java, Gradle and JSON. These checks detect literal copies, not all semantic duplication; the platform adapters remain intentionally distinct.

The 1.0.2 baseline contained 63 identical source/asset pairs (729,963 redundant tracked bytes); the [consolidation audit](source-consolidation.md) documents how the canonical Python package, bridge and shared UI replaced those copies.

## Cleanup after the 1.1.0 platform releases

- Retain current 1.1.0 screenshot, banner, brand animation, referenced help images, all solvers, tests, sample inputs, external benchmark evidence and source documentation.
- Remove 13 historical screenshots from the current branch after checking every image byte-for-byte against the [1.0.2 source tag](https://github.com/revengeramh/MechFEM/tree/windows-v1.0.2/docs/images). The README's historical examples link to that exact tag, not to removed files. Historical release downloads and tags stay intact.
- Keep stable release history in the [changelog](../CHANGELOG.md) and [archive pre-release notes](archive/pre-release-history.md) separately, without rewriting history or claiming unpublished builds as current.
- The APKs, Windows binaries and Linux archive live in GitHub Releases, not the tracked source tree. No signing credentials belong in the repository. The 1.1.0 Android certificate transition and migration instructions are public; the private key is not.

Run `python scripts/check_repository_hygiene.py` from a Git checkout. CI checks the tracked source for exact duplicates, generated mirrors, and prohibited signing or APK files and reports whitespace-normalized source matches for review. Review any legitimate duplicate explicitly before whitelisting. A nonzero status is a maintenance gate, not evidence about the numerical solvers.
