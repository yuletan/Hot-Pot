# Imperial Hot Pot Tycoon (v2.2) — PACK 2 AI HANDOFF PROMPT
## 3D World Table Service Choreography, VIP Grand Serving, Staff Motion & Stage/Merge/Pot VFX

> **Role:** Lead Roblox Technical Artist, Client 3D Animation Engineer & VFX Architect.
> **Your Mission:** Make the 3D restaurant feel **genuinely alive and theatrical** — choreographing how soup bases and recessed hot pots arrive at tables, how tables are cleared by rolling carts, **VIP / Banquet / Presidential Grand Cloche Serving Ceremonies**, lively **procedural Cook/Server/Manager/Performer animations**, simmering pot steam, **Bian Lian 3D stage spectacle**, and **Auto-Merge `5→1` 3D golden vortex bursts** — all 100% client-side, **ZERO Roblox `Humanoid`s**, and **Samsung Galaxy A10s (`LowFXMode`) safe**!
> **Context:** All source files you need are bundled inside this ZIP archive — you do NOT need GitHub access.

---

## 1. Game Context & v2.2 `72 × 60` World Geometry
- **Game:** *Imperial Hot Pot Tycoon (Roblox v2.2)* — 6 player plots (`72 × 60` studs, 3 floors, 100 seats) facing a Yu Garden night-market street.
- **Exact Plot Transform:**
  ```lua
  PLOT_LAYOUT = {
  	[1] = { Side = -1, Pos = Vector3.new(-53, 0, -72) },
  	[2] = { Side = -1, Pos = Vector3.new(-53, 0, 0) },
  	[3] = { Side = -1, Pos = Vector3.new(-53, 0, 72) },
  	[4] = { Side = 1,  Pos = Vector3.new(53, 0, -72) },
  	[5] = { Side = 1,  Pos = Vector3.new(53, 0, 0) },
  	[6] = { Side = 1,  Pos = Vector3.new(53, 0, 72) },
  }
  -- origin = CFrame.new(info.Pos) * CFrame.Angles(0, if info.Side == 1 then 0 else math.pi, 0)
  ```
- **Key Local Station Anchors (relative to `origin`):**
  - **Floor heights:** Floor 1 `Y = 0`, Floor 2 `Y = 16`, Floor 3 `Y = 32`.
  - **Kitchen Pass:** `(27.5, 0, 8.5)` (Cook stands here!).
  - **Cashier:** `(-28, 0, -15.7)`.
  - **Express Elevator:** `(30, floorY, -23.5)` (Floors 1/2/3 inter-floor shimmer teleport!).
  - **Bian Lian Stage:** `(0, 1.2, 24.25)` (Performer stands here!).
  - **DIY Sauce Bar:** `(1.5, 0.5, -5.5)`.
  - **Manager Station:** `(-24.5, 0, -10.0)`.
  - **Tables:** Exact anchor via `PadConfig.ById[tableId]` and `PadConfig.GetTableAnchor(pad)`.
  - **Recessed `flange_y0` Hot Pot Heights & Uniform Scales (`PotConfig`):**
    - `Normal` / `Booth`: `TableTopY = 3.01`, `PotScale = 1.00`
    - `Rooftop`: `TableTopY = 3.016`, `PotScale = 1.27`
    - `VIP`: `TableTopY = 3.11`, `PotScale = 1.27`
    - `Banquet`: `TableTopY = 3.41`, `PotScale = 1.73`
    - `Presidential`: `TableTopY = 4.61` (includes `1.20` dais plinth), `PotScale = 1.73`
- **Relevant 3D Assets Already in `AssetCatalog.luau` (`ReplicatedStorage.ModelAssets`):**
  - Pots: `Pot_01_Single_v2`, `Pot_02_YinYang_v2`, `Pot_03_QuadGrid_v2`, `Pot_04_NineGridButterBear_v2`, `Pot_05_RoyalDragonBanquet_v2`
  - Hero Dishes: `Dish_01_BeefRollsPlatter`, `Dish_02_SeafoodBoatPlatter`, `Dish_03_ImperialDragonTower`
  - Carts / Robots / Perks: `Prop_RollingSideCart`, `Prop_DeliveryRobot`, `Prop_CompanionBearPlushie`, `Prop_BirthdayCake`, `Prop_SauceBottlesTray`
  - Staff Anchor Rigs (`StaffConfig`): `Staff_Server_Lv1/4/7/10`, `Staff_Cook_Lv1/4/7/10`, `Staff_Manager_Lv1/4/7/10`, `Staff_Performer_Lv1/4/7/10`
  - **Important Fallback Rule:** Every asset MUST work gracefully BOTH when `.glb` models exist in `ReplicatedStorage.ModelAssets` AND when running in greybox fallback mode (no `ModelAssets` folder yet)!

---

## 2. STRICT FILE OWNERSHIP (Zero Merge Conflict with Pack 1!)

**You ONLY create or edit these 3 files:**
1. `src/client/Controllers/NPCAnimatorController.luau` *(choreographed pot/soup arrival, table clearing cart sweep, VIP grand serving ceremony, procedural Cook/Server/Manager/Performer animations, simmering pot steam & Dragon/Bear pot highlights — preserve ALL existing public APIs: `Init()`, `SetLowFX(enabled)`, `SyncStaffVisuals(plotIndex, profile)`!)*
2. `src/client/Controllers/TableVFXController.luau` *(3D table perk action VFX for FoamSkim/BrothRefill/BoilOverSave/Bear/Birthday, Bian Lian 3D stage spectacle, Auto-Merge `5→1` 3D golden vortex pillar, Kitchen Cook wok-flame burst, DIY Sauce Bar splash, Noodle QTE ribbon burst — preserve ALL existing public APIs: `Init(rootGui)`, `SetLowFX(enabled)`, `SetMyPlotIndex(plotIdx)` AND preserve all `UITheme`-styled perk cards & pooled cash popups!)*
3. `src/client/Controllers/WorldVFXHelpers.luau` *(NEW optional client helper module for clean, pooled/lightweight `ParticleEmitter`, `Beam`, Golden Cloche dome, Wok Flame, Soup Stream, Steam Wisp, and Spotlight builders — strictly `LowFXMode`-aware!)*

**DO NOT edit these files** (owned by Pack 1 or already locked):
- `src/shared/Net/Remotes.luau` *(Pack 1 adds `TableActivityVFX` — in your client code, safely look it up via `local folder = ReplicatedStorage:WaitForChild(Remotes.FOLDER_NAME, 15)` and `folder:FindFirstChild("TableActivityVFX")` or `Remotes.GetEvent("TableActivityVFX")` wrapped in `task.spawn` so it never blocks even if tested standalone!)*
- `src/server/Services/*` *(Pack 1)*
- `src/client/Controllers/HUDController.luau`, `ModalController.luau`, `UITheme.luau`, `CustomerModeUI.luau`, `TutorialController.luau`, `CameraZoneController.luau`, `VisualFleetController.luau`
- `src/client/init.client.luau`

---

## 3. LOCKED SHARED EVENT CONTRACT FROM PACK 1

Your controllers listen to these Server → Client RemoteEvents:

1. **`DiningVisualEvent`** (existing, enriched with optional fields):
   - `Action = "SeatParty"`:
     `{ PlotIndex, TableId, Floor, Seats, RoomType, IsBanquetGroup, PotModel, PotScale, TableTopY, DishId, DishRarity, CustomerLv, PotTier?: number, IsVIP?: boolean, SoupState?: "Pending" | "Poured" }`
   - `Action = "PourSoup"`:
     `{ PlotIndex, TableId, Floor, RoomType, PotModel, PotScale, TableTopY, PotTier, IsVIP, ByPlayer: boolean }`
   - `Action = "TableClearing"`:
     `{ PlotIndex, TableId, Floor, RoomType, ByPlayer: boolean }`
   - `Action = "Checkout"`:
     `{ PlotIndex, TableId, Floor, Seats, RoomType }`
2. **`TableActivityVFX`** (new event added by Pack 1 — connect via `task.spawn` + `WaitForChild("TableActivityVFX", 20)` so standalone testing never errors):
   - `{ Kind: "KitchenCook" | "PourSoup" | "ClearTable" | "SauceMix" | "NoodleQTE" | "PerkSuccess", PlotIndex: number, TableId: string?, WorldPos: Vector3?, Quality: number?, PerkType: string?, IsVIP: boolean?, ByPlayer: boolean? }`
3. **Existing events already in `Remotes.luau`:**
   - `BianLianState`: `{ PlotIndex, OwnerUserId, ActiveDurationSec, CooldownSec }`
   - `AutoMergeToast`: `{ Category, Role?, FromTier, ToTier, UnitName, CascadeDepth }` *(also use `activePlotIndex` for your own plot's golden vortex!)*
   - `TablePerkSpawned`: `{ PerkId, PerkType, TableId, TipBonusMult, ExpiresAt }`

---

## 4. Detailed 3D Animation & VFX Requirements

### Feature 1: Choreographed Soup Base Pour & Hot Pot Table Placement (`NPCAnimatorController.luau`)
Instead of a pot simply popping onto the table instantaneously on `SeatParty`:
1. **Kitchen-to-Table Delivery Run (~1.8s):**
   - Spawn a lightweight pooled/temporary **Server Runner** (or `Prop_DeliveryRobot` / `Prop_RollingSideCart` on higher zones) starting from the **Kitchen Pass** `(27.5, 0, 8.5)` on Floor 1 — or emerging with a **0.4s Gold Lantern shimmer from the Express Elevator `(30, floorY, -23.5)`** on Floors 2 & 3!
   - Smoothly CFrame-interpolate the runner along a clean waypoint path (respecting floor height) carrying the hot pot vessel + dish platter toward the target table edge.
2. **Recessed Pot Drop-In & Soup Base Pour:**
   - When the runner reaches the table, **smoothly lower the recessed `flange_y0` pot** from `TableTopY + 1.4` down to `TableTopY` (`Back.Out` / smooth ease-out curve over `0.45s`) so it slots cleanly into the hollowed table well!
   - On `Action = "PourSoup"` (whether player-triggered `ByPlayer == true` or auto-poured after 3s):
     - Play a crisp **0.65s Golden/Crimson Broth Pour Stream** (glowing arched beam or tilting broth kettle + rising droplet/splash burst inside the pot rim) — extra golden sparkle if `ByPlayer == true`!
   - **Continuous Simmering Pot Steam & Broth Glow:**
     - Attach subtle, low-particle-count (`Rate = 4..6`, disabled in `LowFXMode`) rising warm steam wisps above active dining pots.
     - For **Tier 4 (`9-Grid Chongqing Butter Bear`)**: gently bob/melt-settle the butter bear topper and emit spicy crimson-gold ember flecks!
     - For **Tier 5 (`Royal Dragon Banquet`)**: add a slow-orbiting **Imperial Gold Dragon Halo ring** + shimmering golden steam!

### Feature 2: Table Clearing Choreography (`NPCAnimatorController.luau`)
- When `Action = "TableClearing"` arrives (or fallback on `Action = "Checkout"`):
  - If `ByPlayer == true`: immediate sparkling **"Clean Sweep!"** burst (plates zip upward/fade in `0.35s` with crisp turquoise/gold clean sparkles!).
  - If `ByPlayer == false` (AFK auto-clear): roll a lightweight **`Prop_RollingSideCart`** (or Server Runner) up to the table edge over `0.9s`, smoothly lift/scale-shrink the used dish platter & recessed pot onto the cart tray (`0.4s`), sweep the cart back toward the Kitchen Pass / Express Elevator (`0.9s`), and flash a quick clean-table gleam!
- Guarantee zero leaked parts: every temporary runner/cart/prop is strictly destroyed or returned to a fixed cap pool when finished or if a new `SeatParty` arrives early on the same table!

### Feature 3: Special VIP / Banquet / Presidential Grand Serving Ceremony (`NPCAnimatorController.luau`)
When `ev.IsVIP == true` (VIP `包厢`, Banquet `Lazy Susan`, Rooftop, Presidential `水榭`, or Legendary/Mythic dish / Tier 4–5 pot):
1. **Grand Procession:** A Server Runner (with gold trim/lantern aura) marches in carrying a **Shiny Imperial Gold Cloche Dome** (procedural polished gold hemisphere + top finial ring sitting over the hero platter!) along with the recessed pot.
2. **The Cloche Reveal (`~1.2s` dramatic beat):**
   - Places the cloche-covered platter at the center/rim of the VIP table (`Lazy Susan` / Presidential plinth).
   - Smoothly **lifts the Golden Cloche upward by `+2.2` studs with a slight tilt** (`0.55s` ease-out), unleashing a **theatrical golden dry-ice steam cloud + radial sparkle ring** as the Hero Dish (`Dish_02_SeafoodBoatPlatter` / `Dish_03_ImperialDragonTower`) scales/pops into view!
   - On **Banquet & Presidential tables** (`IsBanquetGroup == true`), seated VIP guests do a synchronized cheerful bounce/celebration bob!
   - In `LowFXMode`, skip heavy particles and perform only the clean cloche lift + simple gold flash so low-end mobile phones stay silky smooth.

### Feature 4: Procedural Staff Character Animations (Cook, Server, Manager, Performer — ZERO `Humanoid`s!)
Upgrade the stationary staff spawned by `SyncStaffVisuals` in `NPCAnimatorController.luau` so they are no longer frozen statues:
- Keep a lightweight `animatedStaff` table updated inside the single existing `RunService.Heartbeat` loop (distance-culled or throttled cleanly, paused/minimal in `LowFXMode`):
  - **Cook at Kitchen Pass `(27.5, 0, 8.5)`:** Rhythmic **wok-tossing & ladle-stirring sway** (gentle torso bob + pitch/yaw toss pulse every `~1.8s` + tiny subtle wok-fire ember puff in Normal FX; surges into a dramatic **Wok Flame Burst** whenever `TableActivityVFX { Kind = "KitchenCook" }` fires!).
  - **Server:** Attentive **tray-balance sway & subtle greeting bow** on idle, plus active delivery runs during `SeatParty` / `TableClearing`.
  - **Manager:** Crisp **clipboard-check nod & slow side-to-side scan** overseeing the hall.
  - **Performer on Bian Lian Stage `(0, 1.2, 24.25)`:** Graceful **opera-stance sway** on idle; during an active **Bian Lian Stage Show (`BianLianState`)**, performs a dramatic **360° spinning cape flourish every 2.5s** with a **rapid glowing face-mask color flash** (Crimson → Imperial Gold → Jade → Royal Blue → White) above/on the Performer!
- **Rig-Safe Animation Rule:** Animate via `PivotTo` offsets on the model root (and optionally tilt child parts named like `*Arm*`/`*Head*`/`*Wok*` only if unanchored/safe — never assume a specific bone tree so BOTH imported GLBs and fallback greybox Parts animate cleanly with zero errors!).

### Feature 5: In-World 3D VFX Spectacles (`TableVFXController.luau` + `WorldVFXHelpers.luau`)
Wire all missing 3D world feedback into `TableVFXController.luau` (keeping every existing `UITheme` perk button & pooled floating cash popup intact!):
1. **Active Table Perk 3D Indicators & Harvest Bursts:**
   - When `TablePerkSpawned` fires for a table on the player's plot:
     - `BoilOverSave`: Spawn urgent bubbling **red-orange boiling foam bubbles** + pulsing warning glow ring right over the pot until claimed or expired!
     - `FoamSkim`: Spawn floating **creamy white broth foam puffs** drifting on top of the pot.
     - `BrothRefill`: Spawn a gently pulsing **golden low-broth shimmer ring** + tiny hovering ladle/kettle indicator.
     - `CompanionBear` / `BirthdaySwarm`: Keep spawning `Prop_CompanionBearPlushie` / `Prop_BirthdayCake` with a lively **bouncy pop-in scale** + warm sparkle aura (Birthday adds festive rising confetti!).
   - When claimed (`TableActivityVFX { Kind = "PerkSuccess" }` OR local button tap): burst crisp golden/green success sparkles right over that table and clean up the warning VFX immediately!
2. **Bian Lian Stage Show 3D Spectacle (`BianLianState`):**
   - For the full `ActiveDurationSec` (`25s`), spawn **2 sweeping Crimson & Gold Stage Spotlights** (lightweight translucent cone beams or `PointLight` + `Beam` rigs) framing the Bian Lian Stage `(0, 1.2, 24.25)` + periodic golden confetti/petal bursts! Clean up cleanly when the 25s ends.
3. **Auto-Merge `5→1` 3D Golden Swirl Pillar (`AutoMergeToast`):**
   - When `AutoMergeToast` fires on the local player's plot, spawn a **`2.2s` rising Golden Vortex Pillar** (translucent spinning gold cylinder/ring + rising gold sparkles) at the Rear Dock (for Suppliers) or Kitchen/Main Hall (for Staff) so every `5→1` merge feels magical in 3D space too!
4. **DIY Sauce Bar & Noodle Dance QTE Bursts (`TableActivityVFX`):**
   - `SauceMix`: Colorful crimson/sesame/scallion swirl burst over `(1.5, 2.5, -5.5)`.
   - `KitchenCook`: Dramatic rising **Wok Flame + golden steam burst** over `(27.5, 3.2, 8.5)` scaled by `Quality`.
   - `NoodleQTE`: Flowing golden noodle-ribbon arc sparkle burst above the Bian Lian Stage `(0, 4.0, 24.25)`.

---

## 5. Performance & Technical Guardrails (TRAP 2 & Samsung Galaxy A10s)
1. **Strict `--!strict` Luau** across all 3 files, zero syntax or type errors.
2. **ZERO `Humanoid` instances & ZERO `PathfindingService` calls** anywhere.
3. **Hard Caps & Cleanup (No Memory Leaks):**
   - Cap simultaneous choreographed delivery/clearing runners to **`12` across all plots** (`4` in `LowFXMode`).
   - Cap active simmering pot steam emitters to **`18` per plot** (`0` in `LowFXMode`).
   - Keep `MAX_POOLED_POPUPS = 15` and `PlaybackState.Completed` reuse guard in `TableVFXController.luau`.
   - Every temporary 3D VFX part/emitter MUST have a deterministic lifetime cleanup (`task.delay` + table removal) — never leak orphaned parts in `Workspace`!
4. **`LowFXMode` Compliance:** When `SetLowFX(true)` is called, immediately disable/destroy continuous pot steam, spotlights, confetti, and heavy particles while preserving clean readable animations (pot drop-in, cloche lift, perk pop-in, pooled cash text).
5. **Preserve ALL Existing `UITheme` Perk UI & Public APIs:** Do NOT regress any of the v2.2 `UITheme` polish in `TableVFXController.luau` (`MIN_TOUCH`, responsive `MaxPerks = 2` compact / `3` normal, Bian Lian clearance, `UITheme.SetLowFX(enabled)` propagation).

---

## 6. Deliverable Format
Package your final output as a single ZIP named **`ImperialHotPot_Pack2_Output.zip`** containing:
```text
src/client/Controllers/NPCAnimatorController.luau
src/client/Controllers/TableVFXController.luau
src/client/Controllers/WorldVFXHelpers.luau   (if created)
INTEGRATION_NOTES.md   (summary of choreography, particle caps, and Studio test steps)
```
