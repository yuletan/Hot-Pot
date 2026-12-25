# Imperial Hot Pot Tycoon (v2.2) — UI Visual Reference, Font Spec & External AI Handoff

## 1. Visual Reference Mockups (Give These Directly to the UI AI)

### A. In-Game Minimalist Cross-Play HUD (`01_hud_ingame_mockup` — with Right-Side Playtime Rewards)
![In-Game Minimalist Cross-Play HUD Mockup](../assets/ui_references/01_hud_ingame_with_rewards.jpg)

### B. Modals, Cards, Customer Mode & 3D Button States (`02_modals_and_button_states`)
![Modals and 3D Button State Spec](../assets/ui_references/02_modals_and_button_states.jpg)

> [!NOTE]
> The mockup sheet is a **visual style & depth reference**. Keep our real game data exact: **31 Dishes (`>= 3` per Chef Lv 1–10)**, **5-Star Mastery (`25 / 150 / 750 / 3,000 / 10,000`)**, and **8 Daily Playtime Rewards** (Coins, Speed Boost, 2× Customers 5m, 15m/30m AFK Time-Skip).

---

## 2. Locked Roblox Typography (Clean, Modern, Zero Weird Fonts)

Replace ALL fonts across every UI script with Roblox's crisp modern built-in **`FontFace`** pairing (zero external font upload needed, sharp at `52px` on phones and `4K` on PC):

| UI Role | Locked `FontFace` | Weight | Why |
| :--- | :--- | :--- | :--- |
| **Headers, Cash Numbers, Prices, Buttons, Toasts** | `Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.ExtraBold)` | `ExtraBold` (`800`) / `Heavy` (`900`) | Geometric, premium, razor-sharp numerals, zero cartoonish/goofy distortion |
| **Body Copy, Descriptions, Tabs, Subtitles, Progress Labels** | `Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.SemiBold)` | `SemiBold` (`600`) / `Medium` (`500`) | Roblox's official modern Gotham successor — crisp legibility at small mobile sizes |

**Never use:** `Cartoon`, `Arcade`, `Bangers`, `Creepster`, `Fantasy`, `Antique`, `Garamond`, `Sarpanch`, `Jura`, `Highway`, `FredokaOne`, or deprecated `Gotham*`.

---

## 3. Copy-Paste Prompt for External UI & Animation AI

Hand the external AI the **2 mockup images above** plus the current UI files from `src/client/Controllers/` (`HUDController.luau`, `ModalController.luau`, `TutorialController.luau`, `CustomerModeUI.luau`, `TableVFXController.luau`) and `src/shared/Config/PlaytimeRewardConfig.luau`, and paste this prompt:

````markdown
You are a Senior Roblox UI Engineer & Motion Designer upgrading the client UI of **Imperial Hot Pot Tycoon (v2.2)** to match the two attached visual reference mockups with tactile 3D depth, smooth hover/press animations, and crisp mobile+PC responsiveness.

### Strict Contracts (DO NOT BREAK)
1. **Preserve every exact RemoteEvent, module return API, and method signature** used by `src/client/init.client.luau`:
   - `HUDController.Init(rootGui, onNavClick)`, `HUDController.UpdateProfile(profile, guestsSeated, guestsCap)`, `HUDController.ShowOfflineModal(summary)`
   - `ModalController.Init(rootGui)`, `ModalController.Toggle(navId)` (`"Index" | "Shop" | "More" | "Rewards"`), `ModalController.UpdateProfile(profile)`
   - `TutorialController.Init(rootGui)`, `TutorialController.UpdateProfile(profile)`
   - `CustomerModeUI.Init(rootGui)`
   - `TableVFXController.Init(rootGui)`, `TableVFXController.SetLowFX(enabled)`, `TableVFXController.SetMyPlotIndex(plotIdx)`
2. **Strict Minimalist Layout Rules (TRAP 10):**
   - **NO bottom hotbar.** **NO Merge button or Fleet UI.**
   - Top-Left: Cash pill (`$42,850` + `+$1.2K/s`).
   - Top-Right: Star Rating pill + Guests `X / Y` pill.
   - Left Vertical Rail: **EXACTLY 3 buttons** (`Index`, `Shop`, `More`), anchored cleanly above the mobile left thumbstick (`AnchorPoint = 0, 0.5`).
   - **Right Upper-Middle Edge:** **Playtime Rewards** gold/red 3D gift-box icon button (`>= 66×66px`, `Position = UDim2.new(1, -14, 0.33, 0)`) showing live countdown (`04:12`) or pulsing green **`CLAIM!`** pill badge when a reward is ready! Opens the **Daily Playtime Rewards Modal** (8 tiers: Coins, `+35%/+50%` Speed Boost 5m, `2× Customers` 5m, `15m / 30m` AFK Time-Skip scaled to `RollingCashPerMin`, firing `Remotes.Events.RequestClaimPlaytimeReward`).
   - Bottom-Right contextual arc (below Rewards): `Bian Lian Ready!` button (visible ONLY when stage unlocked & off cooldown) + optional table perk pills above it.
   - Top-Center: Auto-Merge `5→1` golden celebration banner toast (slides down + fades out automatically).
   - Touch targets strictly `>= 52×52px` on mobile; **zero hover-only tooltips** (hover is purely visual polish on PC; every action works on single tap).
3. **Exact Game Data (ignore placeholder counts in mockup artwork):**
   - Food Index has **31 Dishes (`>= 3` per Chef Lv 1–10)** + **5-Star Mastery** (`25 / 150 / 750 / 3,000 / 10,000`) and **5 Hot Pot Vessels**.
   - Shop has **EXACTLY 4 Gamepasses**: `Fast Walk (39 R$)`, `Auto-Collect (49 R$)`, `2x Cash (89 R$)`, `VIP (129 R$)`. NEVER add an Auto-Merge pass.
   - Customer Mode MUST keep an always-visible `EXIT` button (`>= 52px`) and never pass client-judged dip strings (server evaluates timing).

### Visual Depth & Palette System (Match Attached Reference Sheets)
- **Palette:** Lacquer Red `#8B1E14`, Deep Shadow Red `#56100A`, Warm Cream `#FFF8EE`, Card Ivory `#FFFDF8`, Imperial Gold `#F5B841`, Gold Shadow `#B87D14`, Vibrant Green `#4EE44E`, Deep Green `#1F8A2E`, Charcoal Outline `#1E1514`, Locked Slate `#3B302F`.
- **Fonts (strictly use `TextLabel.FontFace` — ZERO `Enum.Font.Gotham*` or novelty fonts):**
  - Display / Numbers / Buttons / Headings: `Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.ExtraBold)`
  - Body / Labels / Subtitles: `Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.SemiBold)`
- **Create a shared `src/client/Controllers/UITheme.luau` helper** so every pill, card, and button gets consistent 3D depth without code duplication:
  - **Outer soft drop shadow** (`BackgroundColor3 = #1E1514`, `BackgroundTransparency = 0.72`, offset `+0, +4px`).
  - **Bottom 3D bevel lip** (darker shade frame `+5px` underneath the face so buttons look chunky & pressable).
  - **Top inner gloss highlight** (`UIGradient` vertical `Rotation = 90`, subtle warm tint at top fading smoothly).
  - **Crisp border** (`UIStroke` `2.5px` Charcoal `#1E1514` + optional inner gold trim stroke on VIP / Auto-Merge / Bian Lian buttons).
  - **Icon slot ready for Gate A PNGs:** Support an `ImageLabel` icon slot on every HUD button, dish card, pot card, and gamepass card with a clean fallback when `IconAssetId == ""`.

### Smooth Motion & Micro-Animations (`TweenService` + `RunService` — LowFX-Safe)
Build reusable helpers in `UITheme.luau` that respect `LowFXMode`:
1. **Tactile 3D Button Component (`UITheme.BindInteractiveButton(btn, faceFrame, options)`):**
   - **Hover (PC `MouseEnter`):** `UIScale` smoothly tweens to `1.04` (`0.14s Back.Out`), face lifts `-2px`, brief diagonal white sheen sweep (`UIGradient` offset tween `0.35s`) across the button face.
   - **Leave (`MouseLeave`):** returns cleanly to `1.00` (`0.14s Quad.Out`).
   - **Press (`MouseButton1Down`):** squashes to `0.95` scale and pushes face down `+3px` onto the bottom lip (`0.08s Quad.Out`) so it physically depresses like a tactile arcade key!
   - **Release (`MouseButton1Up`):** pops back to `1.00` (or `1.04` if hovered) (`0.16s Back.Out`).
2. **Smooth Rolling Cash Counter (`HUDController`):**
   - Lerp displayed cash smoothly over `0.35s` when earning money, with a subtle `1.00 → 1.07 → 1.00` green pop on the Cash text when a big payout lands.
3. **Modal Open/Close Spring (`ModalController` & Offline Bank Modal):**
   - Dimmed backdrop (`0.45` charcoal scrim) fades in over `0.18s`; modal pops from `UIScale 0.88 → 1.00` (`0.24s Back.Out`) on open and `1.00 → 0.92` + fade (`0.14s Quad.In`) on close.
   - Active tab pill slides/cross-fades smoothly between `Dishes` and `Pots`.
4. **Celebration Toast & Contextual Button Pulse:**
   - Auto-Merge `5→1` toast slides down from `Y = -80` with `Back.Out` overshoot, sweeps a golden sheen across the banner, holds `3.4s`, and glides back up smoothly.
   - `Bian Lian Ready!` gently breathes (`1.00 ↔ 1.04` slow sine pulse) with a rotating subtle golden halo behind the mask icon (disabled in `LowFXMode`).
5. **Customer Mode & Perk Cards:**
   - Smooth spring entrance for optional perk buttons sliding in from the right edge (`X + 60 → 0`).
   - Smooth interpolated Spice Meter bar fill with color shift (`Gold → Orange → Crimson` above 75%) and screen-edge pulse warning when near 90% spice!

### Deliverable
Output complete, strict-typed (`--!strict`) Luau files ready to drop straight into `src/client/Controllers/`:
1. `UITheme.luau` (new shared style & animation helper)
2. Updated `HUDController.luau`
3. Updated `ModalController.luau`
4. Updated `TutorialController.luau`
5. Updated `CustomerModeUI.luau`
6. Updated `TableVFXController.luau`
````
