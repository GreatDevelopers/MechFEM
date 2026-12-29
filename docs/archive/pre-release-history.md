# Historical pre-release and withdrawn milestones

Preserved for traceability. These are historical development notes, not current downloads or supported releases.

### Historical pre-release iterations

## 1.0.1rc6 · review fixes

- Keep a clearly labelled valid extreme-fiber stress diagram when the requested rectangular-section geometry is inconsistent. Do not calculate invalid interior shear; allow explicit actual section dimensions and re-solve.
- Independent vertical scrollports for all Help Center topics and article text.
- Move prominent two-row Support to the visual right of appearance settings with Telegram, Email and GitHub shortcuts.
- Add optional animated schematic, result-card reveal and visible interaction feedback; no result interpolation.
- Label axial and outer-fiber normal stresses with their physical meaning and MPa values.

## 1.0.1rc5 · usability refinement

- Use installed B Nazanin for Persian text and native digits, Times New Roman for Latin script and digits throughout both interfaces.
- Make Large details use the full results workspace; Split view visibly restores the drawing alongside results.
- Use periods instead of Persian decimal separators in historical version numbers in the Persian guide.
- Move Support and the update badge into the always-visible application header.
- Add optional subtle ribbon, result, model-guide and solved-status transitions without changing engineering state.

## 1.0.1rc4 · results-workspace candidate

- Moved static result commands above the drawing, with a dedicated side-by-side results workspace, expanded Mohr details and one-click return to the sketch.
- Moved model-specific help into its own dialog; responsive searchable help with wrapped text and tables.
- Added bilingual compact-window acceptance coverage without changing mechanical calculations.

## 1.0.1rc3 · CAD usability candidate

- Canvas-first workspace with tabbed command manager, command search, model tree and docked results.
- Rapid contextual member-point stress controls, principal-result summary and compact plots with expandable numeric details.
- Planar normal mode playback uses persistent SVG paths, selectable modes, normalized amplitude/speed and reference toggle.
- Engineering solvers and sign conventions unchanged. Windows acceptance and release artifacts must be checked before approval.

## 1.0.1rc2 · refinement candidate

- Reorganized sketch commands into a responsive ribbon, with viewport pan,
  grid visibility, persistent ribbon state, resizable drawing space and
  contextual member shortcuts.
- Added live member-point Mohr circle, signed normal/shear stress, optional
  yield ratios, stress distribution, station marker and report exports.
  Interior shear is allowed only for explicitly confirmed consistent
  rectangular geometry; no copied or guessed member forces.
- Added comprehensive bilingual offline searchable Help, F1 and contextual
  guidance, detailed tutorials and troubleshooting.
- Added analytical/interaction checks, corrected tiny-view grid behavior,
  updated repository release status and added actual Windows UI preview
  capture. No stable publication or publisher signature is claimed.

## 1.0.1rc1 · release candidate

- Completed the expanded 0.8/0.9 engineering roadmap within the documented scopes: spatial consistent-mass modal analysis, load combinations, exact moving-load envelopes, stress-life fatigue, geometric and uniaxial material nonlinearity, MITC4 plate bending and linear faceted shells.
- Added reference section/material catalog, SI and US customary conversion/input editing, planar DXF interchange and Abaqus INP export. Actually solved five exported cases in Abaqus/Standard 2023; all 20 nonzero compared results agreed with analytical references within 0.00001%.
- Added Home, three persistent palettes, native animated splash, collapsible/resizable model panels, actual-scale deformation animation and legends, nominal physical catalog section geometry and expanded professional reports.
- Standardized 2D/3D .mfem project extension, preserving legacy JSON; corrected native DXF/INP save names.
- Added optional startup update check, user-requested checksum-verified installer download, and opt-in Authenticode signing workflow. Actual publisher signing requires a trusted credential and is not claimed for this candidate.
- Retained separate explicit publication gates and added a [roadmap audit](../roadmap-audit.md).

## 1.0.0 · withdrawn publication, historical source milestone

- Stabilized the existing documented educational and research workflow.
- Retains the validated numerical methods and versioned project format from 1.0.0rc1.
- Windows and Python distributions share a source version and explicit, separate
  release gates. This marks a stable software interface, not a design certification.

## 1.0.0rc1 · release candidate

- Added independent JS/Python planar solver parity, transient verification,
  and stricter dynamic input validation.
- Versioned 2D and 3D project files; retained loading of legacy JSON files.
- Added real UI roundtrip and bilingual report export tests, native executable
  smoke checks, fresh-runner installer/portable acceptance, and installed
  wheel/sdist analytical checks.
- Unified application, report, and installer version metadata, and made both
  release workflows explicitly opt in to publication.
