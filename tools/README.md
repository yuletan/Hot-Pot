# Imperial Hot Pot Tycoon — 3D Furniture & Audit Comparison Viewer

`tools/model_viewer.html` is a zero-build interactive Three.js 3D viewer for inspecting all **49 exported `.glb` models** (12 standalone furniture pieces, 5 hot pot vessels, 7 props, 13 supplier vehicles, 4 rigged staff anchors + 6 accessories, 3-floor restaurant shell, and 6-plot night-market world) and comparing them side-by-side with an external Audit AI's comparison models.

## How to Launch Locally

Because browsers block `fetch()` against `file://` URLs (CORS), run any static file server from the repository root:

```bash
python3 -m http.server 8000
```

Then open in your browser:
- `http://localhost:8000/tools/model_viewer.html`

## Features
- **Roblox Scale Verification:** Displays live bounding-box dimensions in **Roblox Studs** (`1 stud = 0.28 m`) with a 1-stud grid floor.
- **Mesh Budget Audit:** Computes live triangle counts and per-mesh max triangles against Roblox's `< 20,000` triangle limit (`PASS` / `OVER 20K`).
- **Side-by-Side Audit AI Comparison:**
  - Click **Side-by-Side Audit: ON** to split the viewport with synced 3D orbit cameras.
  - Drop any `.glb` file into the right pane (or place matching filenames in `assets/exports/audit_comparison/<ModelName>.glb` for automatic side-by-side loading).
- **Wireframe & Night-Market Lighting Toggle:** Switch between neutral Studio lighting and warm Night-Market lantern lighting.
