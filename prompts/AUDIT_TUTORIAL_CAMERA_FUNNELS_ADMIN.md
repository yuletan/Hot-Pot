# External AI Security, Gameplay & Telemetry Audit Brief — Imperial Hot Pot Tycoon (Roblox v2.2)

> **Context for Audit AI:** You do NOT need access to GitHub or external files. Everything you need — the **entire Luau codebase (`42` files in `src/`)**, `default.project.json`, `PROJECT_STATE.md`, and both test suites (`tests/run_tests.luau`, `tests/audit_repro.luau`) — is included in this ZIP.

---

## 1. What This Game Is (Locked v2.2 Rules)

**Imperial Hot Pot Tycoon (v2.2)** is a PC & Mobile cross-play Roblox restaurant tycoon built with Rojo + Luau (`--!strict`):
- **World & Plots:** 6 player plots (`72 × 60` studs, 3 floors: F1 `Y=0`, F2 `Y=14.5`, F3 `Y=28.5`) facing a Yu Garden night-market street with rear supply lanes.
- **Progression:** **46 sequential unlock pads** (`Orders 1..46`) + **16 repeatable checkpoint spawners**, **100 seats** (`40/32/28`), **cash-only (`$`)**, **automatic `5→1` merging** (ZERO manual merge UI), **100% Zero-Stall AFK** (optional activities NEVER slow down baseline cooking/dining/checkout).
- **7 A/B Experiments (`EXP-01`–`EXP-07`)** running under a **2-Layer Mutual Exclusion Router** (`L1_Exclusive`: EXP-01/02/03/07 ∩ `L2_Orthogonal`: EXP-04/05/06 → every player enrolls in strictly 2 non-conflicting experiments).
- **Hard Roblox Constraints (Do Not Violate):**
  - **TRAP 4 (DataStore Safety):** Single key `User_{UserId}` with `UpdateAsync` session locking; NEVER save a failed load; offline inspection MUST be strictly read-only (`GetAsync`, never mutating `_Lock`).
  - **TRAP 5 (Server Authority):** Every cash/pad/tutorial/admin action validated strictly server-side with distance/debounce/auth checks.
  - **TRAP 6 (`AnalyticsService` Hard Limits):** Server-only, `<= 10` total unique funnels, Step 1 attaches custom fields, `CustomField01..03` ONLY hold compact enum strings with `< 8,000` total unique combinations (ZERO `UserId`, timestamps, or raw cash numbers in custom fields).
  - **TRAP 10 (Mobile Cross-Play UI):** Single responsive `UIScale` (`>= 0.85`), `>= 62px` design touch targets (`>= 52.7px` real on phones), zero `Gotham` fonts (`Montserrat ExtraBold` + `BuilderSans SemiBold` via `UITheme`), `LowFXMode`-safe for Samsung Galaxy A10s.

---

## 2. Primary Audit Scope (What Was Just Built — Steps 22 & 23)

Please focus deeply on these **4 newly built systems** and how they interact with the rest of `src/`:

### A. ~1-Minute Guided Tutorial with 3D World Guide Arrows
- **Files:** `src/client/Controllers/TutorialController.luau`, `src/server/Services/TycoonPadService.luau`, `src/server/Services/DiningService.luau`, `src/server/Services/PerkActivityService.luau`, `src/client/init.client.luau`
- **What to audit:**
  1. **EXP-02 A/B flow logic (`Variant A` 6-step ~55s vs `Variant B` 3-step ~25s):** Can a player get soft-locked or stuck on any step (e.g., if they have Auto-Collect gamepass so `PendingCashAtCashier` never rises, if they rejoin mid-tutorial, if they already cooked before Step 5, if they buy pads out of order, or if `myPlotIndex` arrives after `ProfileSync`)?
  2. **3D Arrow & Beam Lifecycle:** Does `TutorialGuideArrow3D` / `GuideTrailBeam` / `TutorialGuideOrigin` leak instances or `RenderStepped` connections on respawn, character death, `Skip`, or `Complete`? Are world coordinates accurate for BOTH West (`Side = -1`, `yaw = pi`) and East (`Side = 1`, `yaw = 0`) plots?
  3. **Server Exploit / Bonus Farming:** Can a malicious client spam `RequestTutorialStep` (`"Complete"`, `"Skip"`, `NaN`, `inf`, `-1`, strings) to farm the `+$150` bonus or corrupt `profile.TutorialStep` / funnel counts?
  4. **Mobile & HUD Overlap:** Does the `470×96` tutorial banner collide with `PlayerActivityController` prompts, the tablet/phone Bian Lian button, or thumbstick on compact phones?

### B. Dynamic Camera Zoom / Pan Mini-Cutscenes
- **Files:** `src/client/Controllers/CameraDirectorController.luau`, `src/client/Controllers/PlayerActivityController.luau`, `src/client/Controllers/CameraZoneController.luau`, `src/client/init.client.luau`
- **What to audit:**
  1. **Camera Lockup / Stuck `Scriptable` Mode:** Can `CurrentCamera.CameraType` EVER get stuck in `Enum.CameraType.Scriptable` or leave `FieldOfView` stuck away from `70` (e.g., if two cutscenes overlap, if a player starts Cook QTE during a Milestone pan, dies/respawns mid-pan, or cancels early)?
  2. **Interaction with `CameraZoneController` & `CustomerModeUI`:** Does panning onto Floor 2/3 or zooming into the Kitchen Pass clip through walls, fight `CameraZoneController`, or disrupt a player currently inside `CustomerMode` on another player's plot?
  3. **Coordinate Math on West vs East Plots:** Verify `plotOrigin()` yaw (`Side = -1` vs `Side = 1`) for `MILESTONE_PANS`, Bian Lian stage sweep, and `StartCookFocus`.
  4. **`LowFXMode` & Mobile Comfort:** Are multi-second pans properly suppressed in `LowFXMode` and immediately cancellable on movement?

### C. Full 6-Funnel Analytics & TelemetryAggregator v1.2 (with A/B Breakdowns)
- **Files:** `src/server/Services/ExperimentService.luau`, `src/server/Services/TelemetryAggregator.luau`, `src/server/Services/TycoonPadService.luau`, `src/server/Services/DiningService.luau`, `src/server/Services/PerkActivityService.luau`, `src/server/Services/MonetizationService.luau`, `src/server/Services/CustomerModeService.luau`, `src/server/Services/PlaytimeRewardService.luau`, `src/server/init.server.luau`
- **What to audit:**
  1. **TRAP 6 Strict Compliance:** Count every unique `AnalyticsService` funnel name (`<= 10`), verify `CustomField01..03` cardinality across ALL custom/funnel/economy events (`< 8,000`), and confirm NO `UserId`, timestamp, or raw cash number can leak into `CustomField01..03`.
  2. **Funnel Step Ordering & Cross-Session Behavior:** In Roblox `AnalyticsService`, `LogFunnelStepEvent` requires a consistent `funnelSessionId` and monotonic steps. Check what happens on Step 1 vs Steps 2–10 across joins/rejoins, whether `PadPurchaseMilestones` fires Step 1 properly on the first pad purchase, and whether `Onboarding` Steps 1–8 can fire out of order or skip steps (e.g., EXP-02 Variant B).
  3. **Live vs Ended Telemetry Math (`TelemetryAggregator`):** Check `BuildLiveAllExperimentsReport()` for any double-counting, mutation of live `cohortsByExp`, memory leaks if a player disconnects or fails load, or division-by-zero / `NaN` bugs. Check whether `PadsPurchasedCounts` initialized from `profile.UnlockedPads` on rejoin inflates `purchase_count_by_pad` or `purchase_pct_by_pad` skew across sessions!

### D. In-Game Owner/Admin Analytics Panel & Read-Only DataStore Inspector
- **Files:** `src/server/Services/AdminAnalyticsService.luau`, `src/client/Controllers/AdminPanelController.luau`, `src/server/Services/DataService.luau`, `src/shared/Types/ProfileTypes.luau`, `src/shared/Net/Remotes.luau`, `src/server/init.server.luau`
- **What to audit:**
  1. **Zero-Trust Authorization & Exploit Resistance:** Can ANY non-admin player access `AdminGetOverview`, `AdminGetFunnelStats`, or `AdminInspectUser`, see the `ADMIN` button, or abuse `query` inputs (huge strings, `NaN`, tables, negative IDs) to DoS DataStore/Players API quotas?
  2. **DataStore Safety (`DataService.InspectUserReadOnly`):** Confirm offline lookups NEVER touch `_Lock`, NEVER mutate `profiles` or `loadSucceeded`, and handle missing saves / Studio API disabled / DataStore throttling gracefully. Also check whether the 8 new `PlayerProfile` fields (`TotalPlaytimeSec`, `FirstJoinUnix`, `SessionsCount`, `TotalCustomersServed`, `TotalDishesServed`, `LifetimeCashEarned`, `TotalMerges`, `ActivityCounts`) reconcile cleanly for legacy saves AND stay safely below Roblox's 4 MB DataStore key limit.
  3. **Remote Payload Size & Client UI Safety:** Could `AdminInspectUser` or `AdminGetFunnelStats` return overly large tables, trigger `UITheme` runtime errors (check every `UITheme.*` call signature against `src/client/Controllers/UITheme.luau`!), leak connections on tab re-render, or clip on phones/tablets?
  4. **Accuracy of Displayed Metrics:** Are `AvgPlaytimeMin`, `TotalPlaytimeMin`, `AvgCash`, `TotalCustomersServed`, `LifetimeCashEarned` (check every cash source!), and `SessionSec` computed accurately and consistently?

---

## 3. Existing Automated Checks (Baseline)

Before packaging, all of the following passed locally:
- `tests/run_tests.luau`: **23 / 23 PASS**
- `tests/audit_repro.luau`: **8 / 8 `ok`**
- Luau compile check across all `42 / 42` `.luau` files in `src/`: **0 errors**, **0 `Gotham` fonts**

---

## 4. Requested Audit Output Format

Please deliver a structured audit report containing:
1. **Verdict Summary:** Ship-ready vs. Fix-before-Studio-playtest, and top 3–5 highest-impact findings.
2. **Findings by Severity (`Blocker` / `Critical` / `High` / `Medium` / `Low`):** For each issue, give exact **File + Line(s)**, **Root Cause**, **User/Exploit/Data Impact**, and **Recommended Fix**.
3. **Specific Edge-Case Checklist Results:** Explicit Pass/Fail on:
   - Tutorial Variant A & B soft-lock / Auto-Collect / rejoin / West-East plot arrow tests
   - CameraDirector `CameraType` & `CameraZoneController` / `CustomerMode` conflict check
   - TRAP 6 `AnalyticsService` funnel count, step ordering & custom field cardinality audit
   - Admin zero-trust auth, DataStore lock safety & `UITheme` call-signature audit
4. **Optional Repro Script or Patch Suggestions:** Concrete Luau snippets for any Blocker/Critical/High issues you find.
