# Multi-AI 3D Asset & World Map Production Suite (5 Self-Contained Prompts, 4 Performance LODs Each)

This directory contains **5 completely self-contained prompts** designed to be handed to **5 different AI models** (4 individual-asset specialists + 1 full night-market street world builder) to generate a complete, modular, mix-and-match **4-LOD (`VL / L / M / H`)** asset library for **Imperial Hot Pot Tycoon (Roblox v1.0)**.

## Do You Need to Give the AIs Anything Besides the Prompt?

- **No!** Every prompt below is **100% self-contained** — it embeds the complete Imperial Hot Pot art bible, exact hex color palette, exact Roblox stud scale (`1 stud = 0.28 m`), exact `(0, 0, 0)` base-center origin rules, exact 4-LOD triangle budgets, exact Roblox Studio `< 20,000` tris/mesh cap, exact Plot 1–6 coordinates (for AI #5), and the exact `1920 × 1080` side-by-side 4-LOD PNG render spec.
- Each prompt also includes the public GitHub repository URL (`https://github.com/yuletan/Hot-Pot`) purely as an optional reference in case an AI can browse it, so it works identically whether or not the AI has repo/web access.

---

## 5-AI Production Split (Zero Overlap — 83 Individual Modular Assets + Full Street World Map)

| Prompt File | Target AI | Scope & Individual Pieces | LOD Outputs | 1080p PNGs |
| :--- | :---: | :--- | :---: | :---: |
| [`AI_01_Architecture_Carpets_Screens_Elevators.md`](./AI_01_Architecture_Carpets_Screens_Elevators.md) | **AI #1** | **Batch A (22 pieces):** 3 Imperial Carpets, 2 Privacy Screens/Shields, 3 Elevator pieces (Shaft/Doors/Cab), 6 Modular Walls/Railings/Stairs/Column, Chandelier & Wall Sconce, Neon Sign, Opera Banner, Fu Lion, Rooftop Koi Pond, Arched Bridge & Pagoda Gazebo | `88` `.glb`s (`22 × 4`) + `manifest.json` | `22` (`1920×1080` 4-LOD sheets) |
| [`AI_02_Furniture_Chairs_Counters_Stations.md`](./AI_02_Furniture_Chairs_Counters_Stations.md) | **AI #2** | **Batch B (20 pieces):** 5 Separate Tables, **5 Separate Individual Chairs/Stools/Benches**, Cashier Counter, Kitchen Pass Range, DIY Sauce Bar, Waiting Lounge Bench & Snack Cart, Nail Salon Desk, Tea Lounge Set, Bian Lian Stage, AFK Intake Conveyor, Robot Charging Dock | `80` `.glb`s (`20 × 4`) + `manifest.json` | `20` (`1920×1080` 4-LOD sheets) |
| [`AI_03_Pots_Dishes_Props_Crates_Pads.md`](./AI_03_Pots_Dishes_Props_Crates_Pads.md) | **AI #3** | **Batch C (18 pieces):** All 5 Hot Pot Vessels (Single → Royal Dragon), 3 Hero Dish Platters (Wagyu Rose, King Crab, Dragon Tower), Condiment Set, Rolling Cart, Delivery Robot, Companion Bear Plushie, Birthday Cake, Standard & Gold `2X` Crates, Cash Stack Bundle, Green Tycoon Pad, `[DINE HERE!]` Pedestal | `72` `.glb`s (`18 × 4`) + `manifest.json` | `18` (`1920×1080` 4-LOD sheets) |
| [`AI_04_SupplierVehicles_StaffRigs_Accessories.md`](./AI_04_SupplierVehicles_StaffRigs_Accessories.md) | **AI #4** | **Batch D (23 pieces):** All 13 Supplier Vehicles (Lv 1 Walker → Lv 13 Cosmic Spaceship), 4 Rigged R15 Staff Anchor Characters (`Lv 1/4/7/10`, `.fbx` + `.glb`), 6 Intermediate Staff Accessories | `92` `.glb`s + `16` `.fbx`s + `manifest.json` | `23` (`1920×1080` 4-LOD sheets) |
| [`AI_05_Full_NightMarket_Street_Map.md`](./AI_05_Full_NightMarket_Street_Map.md) | **AI #5** | **Batch E (Full World Map):** Complete cobblestone Night-Market Street, Spawn Plaza `(0, 0, -18)`, North/South Paifang Archways, Lantern Garlands, Street Props, Bamboo Alleys, **6 Empty Flat Player Plot Pads (`48 × 52` studs at `X = ±41`, `Z = -64, 0, +64`)**, & 4-Lane Rear Logistics Corridor | `4` full-map `.glb`s (`VL/L/M/H`) + `world_manifest.json` | `4` (`1920×1080` 4-LOD + Street + Top-Down + Rear Logistics) |

**Grand Total Across All 5 AIs:** **336 `.glb` files + 16 rigged `.fbx` files + 5 JSON manifests + 87 Full HD `1920×1080` comparison PNGs.**

---

## Standard 4-LOD Performance Tier Contract

| Suffix | Tier | Intended Roblox Platform / Graphics Level | Per-Asset Tri Budget |
| :--- | :--- | :--- | :---: |
| `_VL` | **Very Low** | Ultra-Low Mobile / Low-FX Mode / Far LOD | `80 – 400` tris |
| `_L` | **Low** | Standard Mobile / Tablet | `350 – 1,200` tris |
| `_M` | **Medium** | Desktop Default / High-End Mobile | `1,100 – 4,200` tris |
| `_H` | **High** | Ultra PC Showcase (strictly `< 20,000` Roblox cap) | `3,800 – 15,000` tris |

Once any AI delivers its `.zip` / folder of `.glb`s + `manifest.json`, drop the outputs back into this repo so we can inspect all 1080p renders, run automated geometry/origin audits, and wire the winning LODs directly into Roblox Studio (`Low-FX Mode` swaps `_VL`/`_L` while Desktop uses `_M`/`_H`!).
