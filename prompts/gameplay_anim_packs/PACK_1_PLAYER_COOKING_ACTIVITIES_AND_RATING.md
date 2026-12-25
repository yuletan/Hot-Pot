# Imperial Hot Pot Tycoon (v2.2) — PACK 1 AI HANDOFF PROMPT
## Player Interactive Cooking, Soup Pour / Table Clear Assists, Noodle QTE & Star Rating Gameplay

> **Role:** Lead Roblox Luau Gameplay & UI Systems Engineer.
> **Your Mission:** Implement **100% optional, rewarding active gameplay loops** that players can perform inside their restaurant (cooking at the Kitchen Pass with a **player character cooking animation**, pouring soup base into recessed pots, clearing tables early, playing the Noodle Dance QTE, and benefiting from a meaningful `3.0★ → 5.0★` Star Rating multiplier) while strictly preserving our **Zero-Stall AFK Contract**, **server-authoritative anti-exploit rules**, and **zero file conflicts with Pack 2**.
> **Context:** All source files you need are bundled inside this ZIP archive — you do NOT need GitHub access.

---

## 1. Game Context & Architecture Snapshot
- **Game:** *Imperial Hot Pot Tycoon (Roblox v2.2)* — 6 player plots (`72 × 60` studs, 3 floors, 100 seats) facing a Yu Garden night-market street.
- **Core Rule (Zero-Stall AFK):** Tables ALWAYS seat, cook, dine, pay at Level 1 Cashier, and clear automatically at `100%` baseline speed even if the player stands completely still. Every active mechanic you build is a **bonus speed-up / tip burst / StarXP booster**, NEVER a mandatory chore that blocks AFK income.
- **UI Design System (Locked):** All client UI MUST be built through `src/client/Controllers/UITheme.luau` (`Montserrat ExtraBold` display + `BuilderSans SemiBold` body, **ZERO `Enum.Font.Gotham*`**, Lacquer Red `#8B1E14`, Warm Cream `#FFF8EE`, Imperial Gold `#F5B841`, Vibrant Green `#4EE44E`, Charcoal `#1E1514` outlines, `MIN_TOUCH = 62` so touch targets stay `>= 52px` at `0.85` `UIScale`, and `UITheme.IsLowFX()` respected).
- **Plot Geometry (`72 × 60`, v2.2):**
  - 6 plots at `X = ±53, Z = -72 / 0 / +72` (`Side = -1` yaw `π`, `Side = +1` yaw `0`).
  - **Kitchen Pass station:** local offset `(27.5, 0, 8.5)` on Floor 1.
  - **DIY Sauce Bar:** local offset `(1.5, 0.5, -5.5)` on Floor 1 (`z1b_diy_sauce_bar`).
  - **Bian Lian Stage:** local offset `(0, 1.2, 24.25)` on Floor 1 (`z1b_bian_lian_stage`).
  - **Tables:** retrieved cleanly via `PadConfig.ById[tableId]` and `PadConfig.GetTableAnchor(pad)`.

---

## 2. STRICT FILE OWNERSHIP (Zero Merge Conflict with Pack 2!)

**You ONLY create or edit these 5 files:**
1. `src/shared/Net/Remotes.luau` *(add the 4 new RemoteEvents defined in §3)*
2. `src/shared/Config/EconomyConfig.luau` *(add Star Rating payout & VIP roll helpers — preserve ALL existing signatures!)*
3. `src/server/Services/PerkActivityService.luau` *(add server handlers for Cooking, Soup Pour, Table Clear, blended StarRating, and `TableActivityVFX` broadcasts)*
4. `src/server/Services/DiningService.luau` *(apply StarRating multiplier + brief optional non-stalling `SoupPending` & `Clearing` windows + emit enriched `DiningVisualEvent` fields for Pack 2)*
5. `src/client/Controllers/PlayerActivityController.luau` *(NEW file — Kitchen Cook QTE UI, Noodle Dance QTE UI, contextual Pour Soup / Clear Table prompts, AND local player character procedural animations for cooking/pouring/clearing!)*

**DO NOT edit these files** (owned by Pack 2 or repo integrator):
- `src/client/Controllers/NPCAnimatorController.luau` *(Pack 2)*
- `src/client/Controllers/TableVFXController.luau` *(Pack 2)*
- `src/client/Controllers/HUDController.luau`, `ModalController.luau`, `UITheme.luau`, `CustomerModeUI.luau`, `TutorialController.luau`
- `src/client/init.client.luau` *(instead, provide the exact 4-line hookup snippet in your `INTEGRATION_NOTES.md`, e.g., `PlayerActivityController.Init(rootGui)`, `SetMyPlotIndex(plotIdx)`, `UpdateProfile(profile)`)*

---

## 3. LOCKED SHARED CONTRACT WITH PACK 2 (Must Match Exactly!)

### A. New RemoteEvents in `src/shared/Net/Remotes.luau`
Add these 4 entries to `Remotes.Events` (keep every existing entry intact):
```lua
-- Client -> Server
RequestCookDish = "RequestCookDish",         -- (accuracy: number 0..1)
RequestPourSoupBase = "RequestPourSoupBase", -- (tableId: string)
RequestClearTable = "RequestClearTable",     -- (tableId: string)

-- Server -> Client
TableActivityVFX = "TableActivityVFX",
```

### B. `TableActivityVFX` Payload Schema (Server → `FireAllClients` so nearby players see your spectacle!)
```lua
{
	Kind: "KitchenCook" | "PourSoup" | "ClearTable" | "SauceMix" | "NoodleQTE" | "PerkSuccess",
	PlotIndex: number,
	TableId: string?,
	WorldPos: Vector3?,
	Quality: number?,   -- 0..1 for KitchenCook / NoodleQTE
	PerkType: string?,  -- for PerkSuccess
	IsVIP: boolean?,
	ByPlayer: boolean?,
}
```

### C. Enriched `DiningVisualEvent` Payload Schema (Backward-Compatible!)
1. **`Action = "SeatParty"`** — keep ALL existing fields (`PlotIndex`, `TableId`, `Floor`, `Seats`, `RoomType`, `IsBanquetGroup`, `PotModel`, `PotScale`, `TableTopY`, `DishId`, `DishRarity`, `CustomerLv`) and ADD:
   - `PotTier: number` (`1..5`)
   - `IsVIP: boolean` (`true` when `RoomType` is `"VIP"`, `"Banquet"`, `"Rooftop"`, or `"Presidential"`, OR `PotTier >= 4`, OR `DishRarity == "Legendary"` / `"Mythic"`)
   - `SoupState: "Pending" | "Poured"` (starts `"Pending"` for a brief optional player-pour window, auto-transitions to `"Poured"` after `3.0s` so AFK NEVER stalls!)
2. **`Action = "PourSoup"`** — fired when the player pours soup base OR when the `3.0s` auto-pour finishes:
   ```lua
   {
   	Action = "PourSoup",
   	PlotIndex = plot.PlotIndex,
   	TableId = tbl.TableId,
   	Floor = tbl.Floor,
   	RoomType = tbl.RoomType,
   	PotModel = pot.ModelName,
   	PotScale = PotConfig.GetScaleForRoomType(tbl.RoomType),
   	TableTopY = PotConfig.GetTableTopYForRoomType(tbl.RoomType),
   	PotTier = tbl.PotTier,
   	IsVIP = tbl.IsVIP,
   	ByPlayer = byPlayer, -- true if player assisted, false if NPC auto-poured
   }
   ```
3. **`Action = "TableClearing"`** — fired when a meal finishes (`Checkout`) entering a brief optional `2.5s` player-clear window, OR when the player clears early (`ByPlayer = true`):
   ```lua
   {
   	Action = "TableClearing",
   	PlotIndex = plot.PlotIndex,
   	TableId = tbl.TableId,
   	Floor = tbl.Floor,
   	RoomType = tbl.RoomType,
   	ByPlayer = byPlayer, -- false when meal finishes, true when player taps Clear early
   }
   ```
4. **`Action = "Checkout"`** — keep ALL existing fields intact!

---

## 4. Detailed Feature Requirements

### Feature 1: Interactive Kitchen Cooking Mini-Activity + Player Character Cooking Animation
- **Trigger:** When the player walks within **`12` studs** of their own plot's Kitchen Pass (`plotOrigin * Vector3.new(27.5, 0, 8.5)`), show a clean, non-blocking 3D-styled contextual action pill (`UITheme.Button`, Gold/Lacquer styling, `>= 62px` height): **"🔥 COOK SPECIAL!"** (with cooldown timer if on `10s` cooldown).
- **Mini-Game (2.5s Punchy Timing Bar):**
  - Tapping **"COOK SPECIAL!"** opens a compact bottom-center timing bar (never overlaps mobile thumbstick or jump button; built with `UITheme.Panel` + `UITheme.Button` `"TOSS WOK!"`).
  - A sizzling flame marker sweeps across a target sweet-spot zone (`0.0..1.0`, gold perfect center `0.42..0.58`, green good zone `0.30..0.70`).
  - Tapping `"TOSS WOK!"` (or pressing Space on PC) stops the marker, computes `accuracy` (`0..1`), fires `RequestCookDish(accuracy)`, and closes the mini-bar smoothly with a `"CHEF'S SPECIAL! PERFECT!"` / `"TASTY!"` pop.
- **Player Character Cooking Animation (Works out-of-the-box in Roblox Studio — NO uploaded AnimationId required!):**
  - While the player is cooking (or right on toss), play a smooth **procedural `Motor6D.Transform` / `C0` animation** on `LocalPlayer.Character` (handling **both R15** `RightUpperArm`/`RightLowerArm`/`LeftUpperArm`/`UpperTorso` **and R6** `Right Shoulder`/`Left Shoulder` safely via `pcall` + restoring original `C0` cleanly on completion, cancel, walk-away, or respawn!).
  - Attach a lightweight temporary client-only **Wok/Ladle prop** (simple styled smooth-plastic parts welded to `RightHand` / `Right Arm`) during the 1.2s toss/stir motion and destroy it immediately when done.
  - Also expose an optional `CUSTOM_ANIM_IDS` table at the top of `PlayerActivityController.luau` (`CookWok = ""`, `PourSoup = ""`, `ClearTable = ""`, `NoodleDance = ""`) so if the user later uploads custom Roblox Animation IDs, it plays them via `Animator:LoadAnimation` and falls back to the procedural `Motor6D` animation when empty!
- **Server Validation & Reward (`PerkActivityService.luau`):**
  - Validate: finite `accuracy`, player owns a plot, distance to Kitchen Pass `<= 22` studs, `10s` server cooldown, and `z1a_kitchen_pass` unlocked (or starter plot).
  - Reward:
    - Instant cash tip burst: `math.max(25, math.floor(math.max(40, profile.RollingCashPerMin * 0.28) * (0.6 + 0.9 * clampedAccuracy)))`
    - **`+15 StarXP`** (scaled by accuracy: `+8` normal, `+15` perfect)
    - Sets a **`ChefSpecialBuff`** on the player's next served table (`+35%` payout on next bill via `DiningService.GrantNextTableBonus(userId, 0.35)` — consumed once!).
    - Fires `TableActivityVFX` (`Kind = "KitchenCook"`, `WorldPos = kitchenWorldPos`, `Quality = clampedAccuracy`, `ByPlayer = true`) + `FloatingCashPopup`.

### Feature 2: Optional "Pour Soup Base!" & "Clear Table!" Assists (Zero AFK Stall!)
- **How `DiningService.luau` tracks them without slowing AFK:**
  - When `SeatParty` fires, set `tbl.SoupPoured = false`, `tbl.SoupAutoTimer = 3.0`. Every tick while `State == "Dining"` and `not tbl.SoupPoured`, decrement `tbl.SoupAutoTimer`. When it hits `0`, set `tbl.SoupPoured = true` and fire `DiningVisualEvent { Action = "PourSoup", ..., ByPlayer = false }`. Notice `tbl.TimerSec` (the meal timer) STILL ticks down normally the whole time — **ZERO AFK stall!**
  - If the player triggers `RequestPourSoupBase(tableId)` while `tbl.State == "Dining"` and `not tbl.SoupPoured` (within `18` studs of the table):
    - Mark `tbl.SoupPoured = true`, add **`+25%`** bonus to `tbl.PendingBill` immediately, award **`+8 StarXP`**, fire `DiningVisualEvent { Action = "PourSoup", ..., ByPlayer = true }` + `TableActivityVFX { Kind = "PourSoup", ... }` + `FloatingCashPopup`.
    - Client plays a crisp **0.9s procedural Pour Kettle animation** on `LocalPlayer.Character` (tilting right arm with a temporary golden broth kettle prop!).
  - When a meal finishes (`Checkout`), set `tbl.ClearingActive = true` for the `openWaitSec` duration (`~2.0s` / `0.8s` with Nail Salon) and fire `DiningVisualEvent { Action = "TableClearing", ..., ByPlayer = false }`.
  - If the player triggers `RequestClearTable(tableId)` while `tbl.State == "Open"` and `tbl.ClearingActive` (within `18` studs):
    - Immediately finish clearing (`tbl.ClearingActive = false`, `tbl.TimerSec = math.min(tbl.TimerSec, 0.15)` so the next guest seats almost instantly!), award an instant small tidy tip (`max(15, RollingCashPerMin * 0.12)`) + **`+5 StarXP`**, fire `DiningVisualEvent { Action = "TableClearing", ..., ByPlayer = true }` + `TableActivityVFX { Kind = "ClearTable", ... }`.
    - Client plays a quick **0.7s procedural Table Sweep/Wipe animation** on `LocalPlayer.Character`.
- **Client Contextual Prompt (`PlayerActivityController.luau`):**
  - Track active `SoupPending` and `TableClearing` tables on the player's own plot from `DiningVisualEvent`.
  - When the player walks within `12` studs of an eligible table, show a single clean contextual button (`"🍲 POUR SOUP (+25%!)"` or `"✨ CLEAR TABLE!"`) right above the bottom-center safe arc (never overlapping Bian Lian, Perk cards, or mobile thumbstick). Priority: Kitchen Cook > Pour Soup > Clear Table (max 1 contextual proximity pill at a time so the HUD stays super clean!).

### Feature 3: Wire Up Noodle Dance QTE Client UI!
- Currently `PerkActivityService.luau` opens `ActiveNoodleQTEUntil` (`18s` when a perk spawns with `z1b_bian_lian_stage` unlocked, or `25s` during a Bian Lian Stage Show) and validates `RequestCompleteNoodleQTE(accuracy)`, **but nothing on the client ever showed a QTE button!**
- Add a sleek **Noodle Dance QTE** prompt inside `PlayerActivityController.luau`:
  - Listen to `BianLianState` (when `OwnerUserId == LocalPlayer.UserId`) and `TablePerkSpawned` (when player owns `z1b_bian_lian_stage`) to surface a compact `"🍜 NOODLE DANCE QTE!"` prompt pill (stays out of the way of Bian Lian & perks).
  - Tapping it opens a 3-beat rhythm/sweep timing ring (or quick 2-second bar) using `UITheme`, plays a celebratory noodle-ribbon wave animation on the player's arms, and fires `RequestCompleteNoodleQTE(accuracy)`!
  - In `PerkActivityService.luau`, also fire `TableActivityVFX { Kind = "NoodleQTE", ... }` and award **`+12 StarXP`** on success (keep ALL existing anti-exploit guards intact so `tests/audit_repro.luau` Test #5 STILL passes with `+$0` on bare spoofed calls!).

### Feature 4: Meaningful Star Rating (`3.0★ → 5.0★`) Reward Loop
- **In `EconomyConfig.luau`:**
  - Add `EconomyConfig.GetStarRatingMultiplier(starRating: number): number`:
    - `3.0★` → `1.00×`, scaling smoothly up to `5.0★` → **`1.25×`** (`1.0 + math.clamp((starRating - 3.0) / 2.0, 0, 1) * 0.25`).
    - Below `3.0★` (if a player got low peer reviews): floors cleanly at `0.95×` so ratings never feel punishing.
  - Add `EconomyConfig.GetStarVIPBonusChance(starRating: number): number`:
    - `0.00` at `3.0★` up to `+0.15` (`+15%` higher customer-level / pot-roll boost) at `5.0★`.
- **In `PerkActivityService.luau` (Blended Star Rating):**
  - Right now, once `profile.ReviewCount > 0`, earning `StarXP` from perks/cooking NEVER affects `StarRating` again!
  - Upgrade to a clean helper `recomputeStarRating(profile)`:
    - Service score from `StarXP`: `serviceStars = 3.0 + math.min(2.0, (profile.StarXP or 0) / 1000)` (`3.0` → `5.0`).
    - If `ReviewCount == 0`, `StarRating = serviceStars`.
    - If `ReviewCount > 0`, blend `60%` peer reviews + `40%` active service `StarXP` (rounded to 1 decimal, clamped `1.0..5.0`) so active cooking, pouring soup, clearing tables, and perks ALWAYS keep helping your restaurant's reputation!
- **In `DiningService.luau`:**
  - Multiply `roomBuffMult` by `EconomyConfig.GetStarRatingMultiplier(profile.StarRating or 3.0)`.
  - Apply any `ChefSpecialBuff` (`+35%` on the next table bill, then clear it).
  - Add `+1` customer-level boost to pot/dish rolls when `math.random() < EconomyConfig.GetStarVIPBonusChance(profile.StarRating or 3.0)`.

---

## 5. Non-Negotiable Technical & Test Guardrails
1. **Strict `--!strict` Luau** across all 5 files, zero warnings/errors.
2. **Existing tests MUST still pass 100%:**
   - `tests/run_tests.luau` (`20/20 PASS` — included in this ZIP for reference!)
   - `tests/audit_repro.luau` (`8/8 ok` — especially Test #5 bare `RequestCompleteNoodleQTE` must yield `+$0`, and Test #7 `RollingCashPerMin` must stay within `0.7x–1.4x` of real revenue!).
3. **Zero `Enum.Font.Gotham*`** anywhere in `PlayerActivityController.luau`. Use `UITheme.Text`, `UITheme.Panel`, `UITheme.Button`, `UITheme.Tween`, `UITheme.OnLayoutChanged`.
4. **Mobile Safe Zones:** Never place any button or QTE bar over the bottom-left thumbstick or bottom-right jump button / Bian Lian / Perk stack. Keep every button `>= 62` design px (`>= 52px` at `0.85` `UIScale`).
5. **Clean Respawn & Disconnect Safety:** Restore `Motor6D` transforms and clean up held props on `CharacterRemoving` / QTE cancel / timer expiry; clean up all server per-player state in `CleanupPlayer(userId)`.

---

## 6. Deliverable Format
Package your final output as a single ZIP named **`ImperialHotPot_Pack1_Output.zip`** containing:
```text
src/shared/Net/Remotes.luau
src/shared/Config/EconomyConfig.luau
src/server/Services/PerkActivityService.luau
src/server/Services/DiningService.luau
src/client/Controllers/PlayerActivityController.luau
INTEGRATION_NOTES.md   (exact 4-line init.client.luau wiring + test checklist)
```
