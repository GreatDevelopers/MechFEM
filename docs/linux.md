# Linux local-browser host (1.1.0)

This source-based host reuses the same composed bilingual Windows UI and
the shared Python numerical bridge. It is not a native Linux installer or hosted web service. Version 1.1.0 adds a local installable PWA shell; see [local web documentation](local-web.md).

## Run on Linux

With Python 3.9+ and a modern browser installed, extract the source,
open a terminal in its root and run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
python linux/launch.py
```

Open the printed address manually if your default browser does not open.
Leave the terminal running for the Python-backed features, and press Ctrl+C when finished. If the offline shell has been installed, browser-only planar work can continue without the terminal. To launch without
automatically opening the browser: `python linux/launch.py --no-browser`.
The default port is 8765. If busy, choose another with `--port 8766`.
Changing the port changes the browser storage origin, so recent drafts and
preferences may not follow. Export important projects to .mfem before quitting.

## Scope and limitations

- The shared engine runs on the same machine; the service binds only to
  127.0.0.1. No public deployment, cloud upload or automatic update requests.
  Same-origin restrictions, per-session request token and an action allowlist
  protect the calculation endpoint from ordinary cross-site requests.
- Static planar work remains in the existing browser solver; advanced
  calculations use the existing Python engine. No new numerical model.
- Browser-managed .mfem, DXF, Abaqus, Word, Excel and CSV downloads; PDF uses
  the browser Print/Save as PDF dialog. The UI does not claim that a file has
  been saved when a browser download/print dialog closes; unsaved warnings can
  remain until the model is reopened. Explicitly verify downloaded files.
- Native Windows OCR, online image recognition, native updater and native OS
  integration are unavailable. The shared offline manual may describe desktop
  controls not present in this host.
- This is a local single-user development host, not a hardened public server.
  Do not bind it to a network, proxy it or share the session with other users.
  Browser history/storage may retain local drafts. No authentication for local
  operating-system users. Engineering use requires independent validation.

No new Windows or Android binary is included. Native acceptance remains a
separate release gate; the currently published 1.0.2 is unchanged.

## Source-based acceptance

- 501 Python tests, including 17 local HTTP/solver and security tests.
- 45 JavaScript tests and 42 existing headless browser regression checks.
- One actual Linux server + Chromium end-to-end test: bilingual UI, stress
  contour at 25 MPa, modal panel, .mfem download/import, Word export and disabled
  image recognition; no external HTTP requests observed.
- Built and installed a development package wheel; ran the CLI on a triangular-load
  example. Native Windows and Android rebuilds are still unverified.

Total: 589 passing automated tests; not a certification or multi-distribution test.
