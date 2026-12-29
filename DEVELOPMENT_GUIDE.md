# ENGAGE — THE YOUNGAGE | Robotics Studio Development & Operations Guide

> **Internal Engineering & Publishing Manual**
> **Version:** `v2026.12.29` | **Audience:** Internal Team, Curriculum Authors, Developers
> *Keep this document outside the public `docs/` web bundle so students, teachers, and school viewers only see the clean Robotics Studio app.*

---

## 1. Architecture Overview

The system splits cleanly into **two isolated directories**:

| Directory | Purpose | Pushed to GitHub? |
| :--- | :--- | :--- |
| `C:\Users\WELCOME\Documents\Venkatesh\PD\` | Web Studio source code, Git repo, GitHub Pages output (`docs/`), build tools | **Yes** *(excludes `node_modules/`, raw photos, internal docs)* |
| `D:\RoboticsStudio\` | Heavy local asset store (raw photos, STEP/STL/GLB models, renders, PDFs, EPUBs, internal exports) | **No** *(local workstation only)* |

### Viewer-Facing Studio (`docs/` — GitHub Pages / Mobile / Tablet / iPad / Desktop)
Students, teachers, parents, and B2B/B2C viewers only access **4 focused screens**:
1. **Home (`dashboard.html`)** — Grade 1–10 quick selector, tappable kit cards, and Featured Builds.
2. **Activities (`dashboard.html#activities`)** — Searchable, Grade-filterable card browser for all **66 builds** (50 Smart Circuit + 16 Magic Straws & Smart Sticks).
3. **Circuit Sandbox (`smart_circuit_sandbox.html`)** — Interactive 9×7 magnetic board with tap-to-place/drag, live Ohm's law solver, OTG plug/unplug, LDR light beam, POT dial, and View in 3D.
4. **3D Builder Viewer (`smart_circuit_studio.html` & `studio3d.html`)** — Progressive step-by-step 3D assemblies (`Assembled / Exploded / Flat-Lay`), "Like Home" humanized explanations, and parts checklists.

### Internal Local-Only Admin (`admin_local.html`)
**Never shipped inside `docs/` or GitHub Pages.** Run locally via `Launch_ETY_Studio.bat`:
- Operations Overview & Component 3D Readiness Breakdown (`36` components, `11` categories)
- Components & 3D Queue (`Photos`, `Models`, `Snap Ports`, `Photo→3D`, `Awaiting CAD`)
- Grade 1–10 Curriculum Matrix editor
- One-Click Manual Compiler (`Combined Grade 1–10 Books`, `Smart Circuit Only`, `Straws & Sticks Only`)
- Pluggable Providers view & `Sync Assets` trigger

---

## 2. Workstation Hardware & Execution Profile

| Component | Current Spec | Notes |
| :--- | :--- | :--- |
| CPU | Intel Core `i5-1145G7` | Handles local Three.js, Typst compiling, Python asset pipelines |
| RAM | `16 GB` | Sufficient for 3D GLB processing and parallel headless renders |
| GPU | Intel Iris Xe (integrated) | No local CUDA required — Photo→3D uses cloud adapter |

| Pipeline Stage | Engine | Mode |
| :--- | :--- | :--- |
| Interactive 3D Viewports | Three.js / WebGL | Local |
| Photo → 3D Mesh Conversion | Cloud Adapter (`config.json`) | API |
| CAD Parts (STEP / STL / GLB) | Local scripts / GLB exports | Local |
| B2B & B2C Activity Books | Typst + Python (5 formats) | Local |
| Step Render Captures | Headless Chrome + WebGL | Local |

---

## 3. Standard Asset & Content Workflow

1. **Add component photos or CAD:**
   Drop all-angle photos into:
   `D:\RoboticsStudio\components\<category>\<part_id>\photos\`
   Or CAD/mesh files into:
   `D:\RoboticsStudio\components\<category>\<part_id>\model\`
2. **Scaffold a new component:**
   ```powershell
   .\tools\scaffold-part.ps1 -Category <cat> -PartId <id> -Name "<Display Name>"
   ```
3. **Sync catalog inventory:**
   Open `admin_local.html` via `Launch_ETY_Studio.bat` and click **Sync Assets**, or run `tools\scan-assets.ps1`.
4. **Update Smart Circuit activities & 3D steps:**
   - Activity definitions & humanized copy: `tools\sc_humanized_content.py`
   - Circuit topology & netlist generator: `tools\generate_smart_circuit_activities.py`
   - Hero renders (`50/50`): `tools\render_sc_heroes.py`
   - Progressive step PNGs (`380` images): `tools\render_sc_steps.py`
5. **Map grades & compile books:**
   - Map activities in `D:\RoboticsStudio\curriculum\grades_1_to_10.json` (or via `admin_local.html` Matrix tab).
   - Compile all 10 Grade books (`Digital PDF`, `Print PDF/A-2b 216×303 mm + 3mm bleed`, `EPUB 3`, `HTML5`, `DOCX`):
     ```powershell
     python tools\generate_combined_manuals.py
     ```
   - Outputs land in `D:\RoboticsStudio\exports\grade_books\Grade_01..10\` plus `B2B_School_Edition_Index.csv` and `B2C_Retail_Catalog_Summary.md`.

---

## 4. Technical Inventory & Hardware Rules

### Smart Circuit Kit (21 Modules, 50 Verified Activities)
- All round metallic rings are **magnets** (no loose jumper wires across all 50 activities).
- `#1 LED`: `+` left, `−` right.
- `#3 RESISTOR`: `330 Ω`. `#14 RESISTOR`: `10 KΩ`.
- `#6 R LED`: 3-color **RGB** cycling LED (never solid red).
- `#08` & `#25`: passive Dark-ON shunt (`ON` in darkness, `OFF` in sun/torch).
- `#33`: true passive NOR shunt (`330 Ω → LED || SLIDER || PUSH`; only `(0,0)` lights LED).
- `#50`: Capstone Zone D capacitor wired in parallel (never series DC-blocking).
- Power ring seating annotated explicitly as `TOP`, `UNDER`, or `BETWEEN`.

### Magic Straws & Smart Sticks (16 Builds, 7 Fixed Components, Grades 1–3)
- **Magic Straws:** rigid orthogonal 6-way yellow cross connectors + smooth curved flexible straws (`0` prong overlaps).
- **Smart Sticks:** strictly 3 fixed rod lengths (`0.16`, `0.24`, `0.36`, `0.0000` length error) + exact molded shapes & C-clip collars.

### Brand Assets Policy
- **Approved ONLY:** `Logo Transparent.png`, `Icon Watermark.png`, `Icon_Watermark_Subtle.png`, plus derived `brand/icons/*.png`.
- **Forbidden in Studio & Manuals:** Never reference or bundle letterhead files (`ETY_Letterhead.*`).
- **Design Aesthetic:** Calm enterprise ERP/CAD styling (`#0B70B8` blue, `#F37E20` orange rule, `#5B9F22` green, `#505355` charcoal, Light default, matte graphite `#18181B`/`#202024` Dark Mode). Zero sci-fi/neon aesthetics.
- **Sandbox Rule:** Never include a Student/Teacher toggle.

---

## 5. Local Server REST API (`tools\studio_server.py`)

Started via `Launch_ETY_Studio.bat` on `http://127.0.0.1:8765/`:
- `GET /api/health` — Server status, Python version, Typst availability
- `GET /api/catalog` — Live `catalog_index.json`
- `GET /api/curriculum` — Live `grades_1_to_10.json`
- `POST /api/scan` — Runs `scan-assets.ps1` and refreshes inventory
- `POST /api/layout` / `GET /api/layout` — Passes custom Sandbox layout to Smart Circuit 3D
- `POST /api/build-manuals` (`target`: `"combined_books"` | `"smart_circuit"` | `"straws_sticks"`) — Triggers manual compiler
- `GET /api/build-status` — Polls manual compiler log output

All static responses include `Cache-Control: no-store` so Microsoft Edge and Chrome never display stale themes.

---

## 6. Pluggable Providers (`D:\RoboticsStudio\config.json`)

| Role | Current Mode | Upgrade Path |
| :--- | :--- | :--- |
| Photo → 3D Conversion | `cloud_api` | Switch `active` to `"local"` on an RTX workstation |
| AI Reasoning & Rewriting | `local` / pluggable | Swap model adapter in `config.json` |
| 3D Viewer & Step Renderer | `local` (Three.js + WebGL) | No change needed |
| Manual Publishing Engine | `local` (Typst + Python) | No change needed |

---

## 7. Publishing Live Updates (GitHub Pages & PWA Auto-Update)

1. Run `Update_Web_Bundle.bat` (or `python tools\build_pages_bundle.py`).
   - Rebuilds self-contained `docs/` (~5.8 MB, 6 minimal Three.js modules in `docs/vendor/three/`).
   - **Excludes** `admin_local.html`, `DEVELOPMENT_GUIDE.md`, `node_modules/`, raw photos, and letterhead files.
   - Copies `manifest.webmanifest`, `sw.js`, and `brand/icons/`.
   - **Auto-bumps version stamp** in `assets\engage_version.js` and `sw.js` (`vYYYY.MM.DD-NN`).
2. Run QA audit:
   ```powershell
   python tools\verify_studio.py
   ```
3. Open **GitHub Desktop** → verify changes → **Commit to `main`** → **Push origin**.
4. GitHub Pages automatically deploys `/docs` within ~1–2 minutes. Installed phones, tablets, iPads, and desktops check `sw.js` using a Network-First strategy and show a **"New version available — Refresh"** prompt.

### Optional Future: Native Store Packaging (Google Play & Apple App Store)
Because `docs/` is already a clean, mobile-first PWA with relative paths and zero server dependency:
- Install Capacitor (`@capacitor/core`, `@capacitor/cli`, `@capacitor/android`, `@capacitor/ios`).
- Set `webDir: "docs"` in `capacitor.config.json`.
- Run `npx cap add android` / `npx cap add ios` and build signed store packages using Android Studio / Xcode.

---

## 8. Regenerating This Document (`.docx` & `.pdf`)

Edit `DEVELOPMENT_GUIDE.md` as the **single source of truth**, then run:
```powershell
python tools\generate_dev_guide_exports.py
```
This exports updated copies to:
- `D:\RoboticsStudio\docs_internal\DEVELOPMENT_GUIDE.docx`
- `D:\RoboticsStudio\docs_internal\DEVELOPMENT_GUIDE.pdf`

---

## 9. Quality Assurance Checklist

- [ ] `python tools\verify_studio.py` reports **0 failures** (brand assets, no letterhead refs, 21 GLBs valid glTF 2.0, 50 activities forward-polarity & topology verified, 0 loose wires, 0 collisions, valid PWA manifest & SW).
- [ ] `docs/` contains **NO** `admin_local.html`, **NO** `DEVELOPMENT_GUIDE.*`, **NO** `ETY_Letterhead.*`.
- [ ] Mobile (`390×844`, `412×915`), iPad/Tablet (`768×1024`, `1024×768`), and Desktop (`1280×720`) pass with **0 horizontal overflow** and unobstructed canvas framing.
- [ ] Light Mode is default on fresh load; Dark Mode uses neutral matte graphite (`#18181B`/`#202024`).
- [ ] QR Share modal opens cleanly with zero external network calls.
