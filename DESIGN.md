# ENGAGE — THE YOUNGAGE | Robotics Studio Design System (`DESIGN.md`)

> Single source of truth for all studio interfaces (Dashboard ERP, Smart Circuit Prototyping Sandbox, Smart Circuit 3D Studio, and Magic Straws & Smart Sticks 3D Studio). Structured following Google Stitch's enterprise `DESIGN.md` specification.

## 1. Visual Direction & Anti-Patterns
- **Aesthetic:** Clean, industrial, high-density **Enterprise ERP & CAD Workbench** (modeled after modern operational tools like SAP Fiori Horizon, Siemens NX, Autodesk Fusion, and Linear Light).
- **Strictly Forbidden:** Neon glows, cyberpunk/sci-fi dark grids, purple/cyan gradients, heavy glassmorphism blur, oversized rounded "AI card" blobs, flashy pulsing borders, or decorative fluff.
- **Core Principles:** Calm neutral surfaces, crisp `1px` structural hairlines, disciplined brand accents, high information density, `tabular-nums` on every technical readout, and immediate scannability.

## 2. Color Tokens (ENGAGE Brand Palette — Enterprise Discipline)
| Token | Hex | Usage |
|---|---|---|
| `--brand-blue` | `#0B70B8` | Primary CTAs, active nav bar indicator, links, focused controls |
| `--brand-blue-hover` | `#085A96` | Primary button hover |
| `--brand-blue-soft` | `#EFF6FB` | Active list/tab tint, selected rows |
| `--brand-orange` | `#F37E20` | 2px header brand rule, restrained milestone/warning accents |
| `--brand-orange-text` | `#B45309` | High-contrast warning text on light backgrounds |
| `--brand-green` | `#5B9F22` | Live server, 3D ready, circuit active, validation passing |
| `--brand-charcoal` | `#505355` | Official brand neutral gray, secondary copy |
| `--canvas` | `#F4F6F8` | App shell background (all-day low eye strain) |
| `--surface` | `#FFFFFF` | Cards, panels, tables, navigation rails |
| `--surface-subtle` | `#F8FAFC` | Secondary toolbars, table headers, inset metric strips |
| `--border` | `#DFE3E8` | Structural hairline dividers |
| `--border-strong` | `#CBD5E1` | Interactive control borders |
| `--text-primary` | `#0F172A` | Page titles, headings, primary values |
| `--text-secondary` | `#334155` | Body copy, table cell values |
| `--text-muted` | `#64748B` | Field labels, timestamps, metadata |
| `--danger` | `#C92A2A` | Short circuits, missing assets, destructive actions |

### Calm Dark Mode (Optional Toggle — Matte Slate, Zero Neon)
- `--canvas: #12171E`, `--surface: #1A212B`, `--surface-subtle: #202936`, `--border: #2C3746`, `--text-primary: #F1F5F9`, `--brand-blue: #3A9BDC`.

## 3. Typography
- **UI Sans:** `"Inter", "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, sans-serif`
- **Technical Mono:** `"Cascadia Mono", "JetBrains Mono", ui-monospace, Consolas, monospace` (strictly for part IDs, file paths, CLI commands, and build logs).
- **Scale:**
  - Page title: `18px / 600 / -0.015em`
  - Topbar module title: `13.5px / 600`
  - Card / section title: `12.5px / 600`
  - Micro section label: `10.5px / 700 / uppercase / +0.06em`
  - Data table cell / button: `12px–12.5px`
  - KPI numerals: `24px / 600 / tabular-nums`

## 4. Layout & Shell Architecture
- **Global Top Header (`48px`):** Sticky/fixed white surface with crisp `2px solid #F37E20` bottom accent line. Left: ENGAGE logo (`Logo Transparent.png`) + divider + module breadcrumb. Right: segmented **Studio Switcher** (`Overview` | `Sandbox` | `Smart Circuit 3D` | `Straws & Sticks 3D`) + utility pill.
- **Secondary Action Ribbon (`36px–40px`, workbenches):** Clean `#F8FAFC` strip with vertically separated tool groups (`POWER`, `EDIT`, `VIEW`, `INSPECT`, `FILE`) — prevents cramped wrapping.
- **Left Navigation Rail (`232px` on Dashboard / `228–268px` on Workbenches):** Persistent white panel separated by `1px solid #DFE3E8`. Active items use a crisp `3px` left `#0B70B8` bar + `#EFF6FB` fill.
- **Geometry:** `6px` radius on buttons/inputs/chips, `8px` radius on cards/panels, `4px` on badges. Flat borders first; subtle micro-shadow only on floating canvas HUD strips.

## 5. Approved Brand Assets
- `brand/Logo Transparent.png` — Primary horizontal header lockup
- `brand/Icon Watermark.png` — Favicon & compact brand mark
- `brand/Icon_Watermark_Subtle.png` — Subtle low-opacity canvas/manual watermark
- **Excluded:** Letterhead files (`ETY_Letterhead.*`) must never be used.
