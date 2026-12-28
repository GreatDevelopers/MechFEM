# Local web / progressive web app candidate

Local source-based web application, not a hosted web service. Run from the
source root (Python 3.9+ and NumPy, see [Linux setup](linux.md)):

```sh
python linux/launch.py
```

Open the printed **127.0.0.1** address in a modern browser. Default port 8765.
In Support, wait for **Offline shell ready**. If the browser offers the
Install app button or Add to Home Screen, use it; support varies by browser
and OS. Manifest, two icons and standalone display mode are present; this
development environment tests the real Chromium service worker, not OS-level
installation on every platform. Keep the same address/port to retain the
same cached shell and local preferences. First use and updates require the
local host to be running. Do not expose the port to the internet.

## Capability boundaries

| Capability | Browser-only (host stopped) | Local Python host running |
|---|---|---|
| 2D beam, frame and truss static solution, reactions, deformations, stress, equilibrium, Mohr circle | Yes | Yes |
| Drafting, model import/export (.mfem), learning, existing local calculations | Yes | Yes |
| Browser-managed Word/Excel/CSV and Print to PDF | Yes | Yes |
| JavaScript analytical checks | Yes | Yes |
| Python analytical checks | Unavailable (reported honestly) | Yes |
| Modal, frequency and transient response, 3D solve, buckling, nonlinear, plate/shell analyses | Requires local host | Yes within existing limits |
| DXF and Abaqus interchange via Python | Requires local host | Yes |
| Native OCR, online vision, native installer/updater | No | No |

No Internet connection is required for analysis. Browser-only mode is not a
full replacement for the Python solver. The support panel and badge indicate
solver reachability, and advanced requests fail with a specific local-host
unavailable message instead of stale results. Use **Check solver connection**
after restarting the local host.

The service worker caches a fixed list of versioned shell resources, including
both language pages, icons, scripts, styles and the static reference catalogue.
It does not intercept POST, API, project, token or result requests. Cache
versions are content-hashed; a fresh shell installs only if all required files
are fetched, and old open pages may retain their prior revision until closed.
No user model is embedded in the cache. Application local draft storage remains
browser-local and is not encrypted by MechFEM; export important model files.
Clear the site's data to remove its local drafts and cached app. This also
removes offline support until the next successful local host load.

The existing CSS prioritizes locally installed B Nazanin glyphs for Persian
and Times New Roman for Latin. These proprietary font files are not included
in the source package; use your own licensed installed fonts. Font files are not included.

## Local API contract (v1)

All routes are loopback-only, bound to 127.0.0.1. Exact Host and Origin checks,
same-origin custom header, ephemeral session token, request sizes and a
single calculation lock are enforced. No CORS permissions are supplied.
Do not use the single-user host as a public server or authenticate other users
through it.

| Method / path | Input | Output |
|---|---|---|
| GET /api/session | Header X-MechFEM-Session: 1 | apiVersion, fresh session token, named capabilities |
| POST /api/project/validate | Schema v1 planar model, JSON | Schema-only validity and counts |
| POST /api/project/solve | Schema v1 planar model, JSON | SI nodal displacement/reaction, member axial force and fixed DOFs |
| POST /api/solve | Existing named bridge action and documented arguments | Existing result JSON or error |

POST requests require Origin matching the printed local origin,
Content-Type application/json and X-MechFEM-Token from the current session.
The token is never placed in cached pages or stored in browser localStorage.
POST project body limit is 2 MB; existing fixed bridge actions retain 6 MB limit.
Non-JSON/duplicate keys, unknown actions, bad origins and unauthorized tokens
are rejected. Project endpoints return 400 for invalid input, 422 for rejected
physical solution, 429 for busy, and 500 for unexpected calculation failures.
Solver result schema and input units are in [CLI documentation](cli.md).
The project API supports the strict planar subset, not arbitrary 3D or draft
metadata. This is a local contract, not a public REST API guarantee.

## Verification evidence

The actual Chromium test installed the service-worker shell, checked its
manifest and cache keys and shut down the real local host process. Both
language pages opened from the cache; a cantilever's 25 MPa outer-fiber
stress, model download and 28 JavaScript verification checks remained
available. The 28 Python quantities were reported unavailable and two
unsupported. Restarting the process at the same origin recovered the modal
calculation with the same frequency. No external HTTP requests were observed.
OS-level PWA installation and a remotely hosted deployment were not tested.
No GitHub publication or public service is included.

Regression evidence for Phase 5: 517 Python tests, 45 JavaScript tests and
46 browser integration/regression tests passed (608 total). The offline/restart
test also ran separately with B Nazanin installed locally; Chromium confirmed
the actual Persian glyph font. The package does not include that font.

Version 1.1.0 adds `POST /api/analysis` for the [v1 analysis envelope](api.md),
using the same origin, session token, request/output bounds and calculation
lock. `GET /api/session` includes the machine-readable catalogue. A rejected
calculation returns HTTP 422. It remains a single-user loopback interface.
