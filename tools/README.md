# 3D 4-LOD Model Viewer (`lod_viewer.html`)

Interactive Three.js inspector for all **84 modular 4-LOD (`VL / L / M / H`) assets** (**336 `.glb` meshes**) across Batches A–E, plus the full **Batch E Night-Market Street World Map** (`assets/ai_batches/catalog_4lod.json`).

## Usage

Because browsers block local `fetch()` calls over `file://`, serve the repository root locally with any static HTTP server:

```bash
cd /path/to/Hot-Pot
python3 -m http.server 8080
```

Then open `http://localhost:8080/tools/lod_viewer.html` in your browser to inspect every model, switch live between `VL` (Mobile Very Low), `L` (Low), `M` (Medium), and `H` (PC High), toggle wireframe, and check real-time triangle counts.
