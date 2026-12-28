# ENGAGE — THE YOUNGAGE | Robotics Manual Studio

Internal ERP, interactive 3D assembly studios, 9×7 Smart Circuit prototyping sandbox, and B2B/B2C Grade 1–10 Activity Book publisher.

## Directory Layout
- `dashboard.html` — ERP Operations Overview, Components, Products, Grade 1–10 Matrix & Publishing Console
- `smart_circuit_sandbox.html` — Interactive 9×7 magnetic baseplate circuit simulator (50 activities)
- `smart_circuit_studio.html` — Three.js 3D studio (21 GLB modules, 50 activities, step-by-step builder)
- `studio3d.html` — Magic Straws & Smart Sticks 3D studio (16 products, 7 components, step-by-step builder)
- `assets/engage_erp.css` — Shared Stitch-based enterprise ERP stylesheet (`DESIGN.md`)
- `brand/` — Approved company logo & watermarks (no letterhead files)
- `sc_assets/` — Smart Circuit `.glb` models and `.svg` circuit symbols
- `docs/` — Clean self-contained GitHub Pages publish bundle (`~5.6 MB`)
- `tools/` — Local Python/PowerShell generators, server, and QA harness

Heavy raw assets, photos, renders, and Grade 1–10 print books live locally on `D:\RoboticsStudio\`.

## Running Locally (Full ERP + Publishing)
Double-click **`Launch_ETY_Studio.bat`** → opens `http://127.0.0.1:8765/dashboard.html`.

## Publishing & Syncing via GitHub Desktop → GitHub Pages
1. Whenever assets/circuits/UI change locally, run **`Update_Web_Bundle.bat`** (refreshes `docs/` in <1s).
2. Open **GitHub Desktop** → **Commit** → **Push origin**.
3. On GitHub repo **Settings → Pages**: Source = `Deploy from a branch`, Branch = `main`, Folder = **`/docs`**.

*(Static GitHub Pages runs the full Dashboard viewer, Prototyping Sandbox, and both 3D Studios live. Local-only actions — `Sync Assets`, saving Matrix to `D:\`, and compiling PDFs — run via `Launch_ETY_Studio.bat`.)*
