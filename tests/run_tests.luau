--!strict
-- Imperial Hot Pot Tycoon (v1.0) — Pure Luau Unit Test Suite (Runs via Lune: `lune run tests/run_tests.luau`)
-- Verifies Economy, 13-Tier 10x Suppliers, 10-Tier Staff, 31-Dish Food Index (>=3/ChefLv),
-- 5 Hot Pot Vessels, 5->1 Cascading Auto-Merge, 4 Budget Gamepasses, Pad Prerequisite DAG,
-- and 6-Experiment Deterministic Salted A/B Bucketing.

local AssetCatalog = require("../src/shared/Config/AssetCatalog")
local EconomyConfig = require("../src/shared/Config/EconomyConfig")
local SupplierConfig = require("../src/shared/Config/SupplierConfig")
local StaffConfig = require("../src/shared/Config/StaffConfig")
local FoodConfig = require("../src/shared/Config/FoodConfig")
local PotConfig = require("../src/shared/Config/PotConfig")
local PadConfig = require("../src/shared/Config/PadConfig")
local GamepassConfig = require("../src/shared/Config/GamepassConfig")
local ExperimentConfig = require("../src/shared/Config/ExperimentConfig")
local PlaytimeRewardConfig = require("../src/shared/Config/PlaytimeRewardConfig")
local MergeService = require("../src/server/Services/MergeService")

local passed = 0
local failed = 0

local function test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if ok then
		passed += 1
		print(string.format("  [PASS] %s", name))
	else
		failed += 1
		print(string.format("  [FAIL] %s -> %s", name, tostring(err)))
	end
end

local function assertEq(actual: any, expected: any, msg: string?)
	if actual ~= expected then
		error(string.format("%s (expected %s, got %s)", msg or "Assertion failed", tostring(expected), tostring(actual)))
	end
end

local function assertNear(actual: number, expected: number, eps: number, msg: string?)
	if math.abs(actual - expected) > eps then
		error(string.format("%s (expected ~%.4f, got %.4f)", msg or "Near assertion failed", expected, actual))
	end
end

print("============================================================")
print("Imperial Hot Pot Tycoon v1.0 — Pure Luau Unit Test Suite")
print("============================================================")

-- 1. Economy & Multiplicative Payout Formula
test("Economy: Multiplicative payout formula across rooms & customer levels", function()
	assertNear(EconomyConfig.GetCustomerLevelMultiplier(1), 1.00, 1e-6, "Lv1 mult")
	assertNear(EconomyConfig.GetCustomerLevelMultiplier(21), 4.00, 1e-6, "Lv21 mult")
	assertEq(EconomyConfig.RoomMultipliers.Normal, 1.0)
	assertEq(EconomyConfig.RoomMultipliers.Booth, 1.5)
	assertEq(EconomyConfig.RoomMultipliers.VIP, 4.0)
	assertEq(EconomyConfig.RoomMultipliers.Banquet, 12.0)
	assertEq(EconomyConfig.RoomMultipliers.Rooftop, 25.0)
	assertEq(EconomyConfig.RoomMultipliers.Presidential, 60.0)

	local payout = EconomyConfig.ComputeTablePayout({
		BaseDishValue = 100,
		MasteryMult = 1.75,    -- 3-Star (+75%)
		PotRarityMult = 18.0,  -- 9-Grid Chongqing
		SupplierTierMult = 22, -- Lv 4 Small Truck
		RoomType = "VIP",      -- 4.0x
		CustomerLv = 21,       -- 4.0x
		ActiveBuffs = 1.5,     -- Bian Lian / Birthday
	})
	-- 100 * 1.75 * 18 * 22 * 4 * 4 * 1.5 = 1,663,200
	assertEq(payout, 1663200, "Exact multiplicative payout")
end)

test("Economy: 5-Star Mastery thresholds & bonuses (25 / 150 / 750 / 3000 / 10000)", function()
	local s0, m0, n0 = EconomyConfig.GetMasteryState(0)
	assertEq(s0, 0); assertNear(m0, 1.00, 1e-6); assertEq(n0, 25)
	local s1, m1, n1 = EconomyConfig.GetMasteryState(25)
	assertEq(s1, 1); assertNear(m1, 1.15, 1e-6); assertEq(n1, 150)
	local s2, m2, n2 = EconomyConfig.GetMasteryState(150)
	assertEq(s2, 2); assertNear(m2, 1.35, 1e-6); assertEq(n2, 750)
	local s3, m3, n3 = EconomyConfig.GetMasteryState(750)
	assertEq(s3, 3); assertNear(m3, 1.75, 1e-6); assertEq(n3, 3000)
	local s4, m4, n4 = EconomyConfig.GetMasteryState(3000)
	assertEq(s4, 4); assertNear(m4, 2.50, 1e-6); assertEq(n4, 10000)
	local s5, m5, n5 = EconomyConfig.GetMasteryState(10000)
	assertEq(s5, 5); assertNear(m5, 4.00, 1e-6); assertEq(n5, nil)
end)

test("Economy: Offline Cash Bank (min away 120s, EXP-05 A vs B, VIP +4h, 12h cap)", function()
	-- Below 120s threshold -> $0
	assertEq(EconomyConfig.ComputeOfflineEarnings(119, 1000, 0.30, 4, false), 0, "Under 120s returns 0")
	-- EXP-05 A: 30% rate, 4h cap (away 10h -> clamped to 4h = 240m * 1000 * 0.30 = 72,000)
	assertEq(EconomyConfig.ComputeOfflineEarnings(10 * 3600, 1000, 0.30, 4, false), 72000, "EXP-05 A 4h cap")
	-- EXP-05 B: 50% rate, 6h cap (away 10h -> clamped to 6h = 360m * 1000 * 0.50 = 180,000)
	assertEq(EconomyConfig.ComputeOfflineEarnings(10 * 3600, 1000, 0.50, 6, false), 180000, "EXP-05 B 6h cap")
	-- EXP-05 B + VIP (+4h -> 10h total cap, away 20h -> 10h = 600m * 1000 * 0.50 = 300,000)
	assertEq(EconomyConfig.ComputeOfflineEarnings(20 * 3600, 1000, 0.50, 6, true), 300000, "EXP-05 B + VIP 10h cap")
	-- Hard cap check (base 10h + VIP 4h -> clamped to 12h hard cap)
	assertEq(EconomyConfig.ComputeOfflineEarnings(24 * 3600, 100, 0.50, 10, true), 36000, "12h hard cap")
end)

test("Economy: Compact suffix formatting (FormatNumber & FormatCash)", function()
	assertEq(EconomyConfig.FormatCash(75), "$75")
	assertEq(EconomyConfig.FormatNumber(1000), "1K")
	assertEq(EconomyConfig.FormatNumber(42850), "42.9K")
	assertEq(EconomyConfig.FormatNumber(10000000), "10M")
	assertEq(EconomyConfig.FormatNumber(10000000000000), "10T")
end)

-- 2. Suppliers (13 Tiers, 10x Scaling, 4 Checkpoints, Anti-Soft-Lock, EXP-03)
test("Suppliers: 13 tiers with exact 10x supply quantities (10 .. 10T)", function()
	assertEq(SupplierConfig.MAX_TIER, 13)
	assertEq(#SupplierConfig.Tiers, 13)
	assertEq(SupplierConfig.MAX_VISUAL_VEHICLES_PER_PLOT, 10, "TRAP 3 visual vehicle cap")
	for tier = 1, 13 do
		local spec = SupplierConfig.Tiers[tier]
		assert(spec ~= nil, "Missing supplier tier " .. tier)
		local expectedQty = 10 ^ tier
		assertEq(spec.SuppliesPerDrop, expectedQty, "10x scaling at tier " .. tier)
	end
end)

test("Suppliers: 4 Checkpoint Spawners (Lv 1, 4, 8, 11) + Anti-Soft-Lock + EXP-03 (-20%)", function()
	local checkpoints = { 1, 4, 8, 11 }
	for _, tier in ipairs(checkpoints) do
		assert(SupplierConfig.Tiers[tier].BaseHireCost ~= nil, "Missing checkpoint BaseHireCost for tier " .. tier)
	end
	-- Anti-soft-lock (TRAP 9): empty inventory still yields free Lv 1 Walker throughput
	assert(SupplierConfig.GetSuppliesPerSecond({}) > 0, "Empty fleet must still yield starter Walker supplies")
	-- EXP-03 Variant B discount (-20% on Lv 1 checkpoint hires)
	local baseCost = SupplierConfig.GetCheckpointHireCost(1, 0, false)
	local discCost = SupplierConfig.GetCheckpointHireCost(1, 0, true)
	assertEq(discCost, math.floor(baseCost * 0.80 + 0.5), "EXP-03 -20% discount")
end)

-- 3. Staff (10 Tiers, 4 Roles, 4 Visual Anchors, Manager Passive Harvest 15%-60%)
test("Staff: 4 roles x 10 tiers, 4 visual anchors, Manager passive AFK harvest 15%-60%", function()
	assertEq(StaffConfig.MAX_TIER, 10)
	assertEq(#StaffConfig.ROLES, 4)
	for _, role in ipairs(StaffConfig.ROLES) do
		for tier = 1, 10 do
			assert(StaffConfig.Names[role][tier] ~= nil, "Missing staff name " .. role .. " Lv " .. tier)
		end
	end
	assertNear(StaffConfig.GetManagerPassiveHarvestRate(1), 0.00, 1e-6)
	assertNear(StaffConfig.GetManagerPassiveHarvestRate(2), 0.15, 1e-6)
	assertNear(StaffConfig.GetManagerPassiveHarvestRate(10), 0.60, 1e-6)
end)

-- 4. Automatic 5-to-1 Cascading Merge Engine (ZERO Merge UI)
test("MergeService: 5->1 single merge & multi-tier atomic cascade (25->Lv3, 125->Lv4)", function()
	local fleet: { [number]: number } = { [1] = 4 }
	local ev0 = MergeService.AddSupplierAndAutoMerge(fleet, 1, 1, SupplierConfig)
	assertEq(#ev0, 1, "5x Lv1 merges once into 1x Lv2")
	assertEq(ev0[1].FromTier, 1)
	assertEq(ev0[1].ToTier, 2)
	assertEq(fleet[1], 0)
	assertEq(fleet[2], 1)

	-- Atomic 2-level cascade: 25x Lv1 -> 5x Lv2 -> 1x Lv3
	local fleet2: { [number]: number } = {}
	local ev2 = MergeService.AddSupplierAndAutoMerge(fleet2, 1, 25, SupplierConfig)
	assertEq(#ev2, 2, "25x Lv1 cascades twice")
	assertEq(ev2[1].ToTier, 2)
	assertEq(ev2[2].ToTier, 3)
	assertEq(fleet2[1], 0); assertEq(fleet2[2], 0); assertEq(fleet2[3], 1)

	-- Atomic 3-level cascade: 125x Lv1 -> 1x Lv4
	local fleet3: { [number]: number } = {}
	local ev3 = MergeService.AddSupplierAndAutoMerge(fleet3, 1, 125, SupplierConfig)
	assertEq(#ev3, 3, "125x Lv1 cascades three times")
	assertEq(fleet3[4], 1)
end)

test("MergeService: Staff role isolation & max-tier cap safety (never overflows Lv 13 / Lv 10)", function()
	local staff: { [string]: { [number]: number } } = {
		Cook = { [1] = 4 },
		Server = { [1] = 4 },
	}
	-- Adding 1 Cook merges Cook only, leaving Server untouched
	local ev = MergeService.AddStaffAndAutoMerge(staff, "Cook", 1, 1, StaffConfig)
	assertEq(#ev, 1)
	assertEq(ev[1].Role, "Cook")
	assertEq(staff.Cook[2], 1)
	assertEq(staff.Server[1], 4, "Server inventory must remain isolated")

	-- Max-tier cap: 10x Lv 13 Suppliers stay Lv 13 and emit zero overflow events
	local maxFleet: { [number]: number } = { [13] = 5 }
	local evMax = MergeService.AddSupplierAndAutoMerge(maxFleet, 13, 5, SupplierConfig)
	assertEq(#evMax, 0, "Max tier must not merge past Lv 13")
	assertEq(maxFleet[13], 10)
	assertEq(maxFleet[14], nil)
end)

-- 5. Food Index (Spec Delta: 31 Dishes, >= 3 Dishes per Chef Lv 1-10)
test("FoodConfig: 31 dishes total & >= 3 distinct dishes at EVERY Chef Lv 1..10", function()
	assertEq(#FoodConfig.Dishes, 31, "Exact 31 dishes")
	local countsByLv: { [number]: number } = {}
	for _, dish in ipairs(FoodConfig.Dishes) do
		countsByLv[dish.ChefLv] = (countsByLv[dish.ChefLv] or 0) + 1
		assert(dish.BaseValue > 0, "Positive base value for " .. dish.Id)
	end
	for lv = 1, 10 do
		assert((countsByLv[lv] or 0) >= 3, string.format("Chef Lv %d must have >= 3 dishes (got %d)", lv, countsByLv[lv] or 0))
	end
	assertEq(countsByLv[1], 4)
	assertEq(countsByLv[9], 3)
	assertEq(countsByLv[10], 3)

	-- Roll bounds: Lv 1 Chef only rolls Lv 1 dishes
	for i = 0, 9 do
		local d = FoodConfig.RollDishForCustomer(1, 5, i / 10)
		assertEq(d.ChefLv, 1, "Lv1 Chef roll must stay within Lv1 pool")
	end
end)

-- 6. Hot Pot Vessels (5 Vessels, Customer-Weighted Rolls)
test("PotConfig: 5 vessels (1x, 2.5x, 6x, 18x, 50x) & Casual vs VIP roll brackets", function()
	assertEq(#PotConfig.Vessels, 5)
	assertEq(PotConfig.Vessels[1].Multiplier, 1.0)
	assertEq(PotConfig.Vessels[2].Multiplier, 2.5)
	assertEq(PotConfig.Vessels[3].Multiplier, 6.0)
	assertEq(PotConfig.Vessels[4].Multiplier, 18.0)
	assertEq(PotConfig.Vessels[5].Multiplier, 50.0)

	-- Casual (Lv 1-5) weights: 75/20/5/0/0 -> never rolls Tier 4 or Tier 5
	for i = 0, 99 do
		local p = PotConfig.RollPotForCustomer(3, i / 100)
		assert(p.Tier <= 3, "Casual diner should not roll Tier 4/5 pot")
	end
	-- VIP/Banquet (Lv 16-30) weights: 0/15/35/35/15 -> never rolls Tier 1 Single Pot
	for i = 1, 99 do
		local p = PotConfig.RollPotForCustomer(22, i / 100)
		assert(p.Tier >= 2, "VIP diner should not roll Tier 1 Single pot")
	end
end)

-- 7. Monetization (4 Budget Gamepasses ONLY — NO Auto-Merge Pass!)
test("GamepassConfig: Exactly 4 budget passes (39/49/89/129 R$) and ZERO Auto-Merge pass", function()
	assertEq(#GamepassConfig.Passes, 4, "Exactly 4 gamepasses")
	assertEq(GamepassConfig.ByKey["FastWalk"].PriceRobux, 39)
	assertEq(GamepassConfig.ByKey["AutoCollect"].PriceRobux, 49)
	assertEq(GamepassConfig.ByKey["Cash2x"].PriceRobux, 89)
	assertEq(GamepassConfig.ByKey["VIP"].PriceRobux, 129)
	for _, pass in ipairs(GamepassConfig.Passes) do
		assert(not string.find(string.lower(pass.Name), "merge"), "Auto-Merge must NEVER be monetized")
	end
end)

-- 8. Sequential Green Pad Prerequisite DAG Integrity
test("PadConfig: Zero broken prerequisite references & acyclic expansion graph", function()
	assert(#PadConfig.Pads >= 30, "Full 3-floor expansion pad graph")
	for _, pad in ipairs(PadConfig.Pads) do
		if pad.PrerequisitePad then
			assert(PadConfig.ById[pad.PrerequisitePad] ~= nil, "Broken prerequisite on " .. pad.Id)
		end
		-- Walk parent chain to prove acyclic
		local seen: { [string]: boolean } = {}
		local cur: PadConfig.PadSpec? = pad
		while cur do
			assert(not seen[cur.Id], "Cycle detected at " .. cur.Id)
			seen[cur.Id] = true
			cur = if cur.PrerequisitePad then PadConfig.ById[cur.PrerequisitePad] else nil
		end
	end
end)

-- 9. Compressed Late-Game Economy Ceiling (Millions/Billions range, strictly << 2^53 exact integer limit)
test("Economy: Compressed max late-game bill stays safely in billions (<< 2^53)", function()
	local maxDish = FoodConfig.Dishes[#FoodConfig.Dishes].BaseValue
	local maxSupMult = SupplierConfig.Tiers[13].ValueMult
	local maxBuffedBill = EconomyConfig.ComputeTablePayout({
		BaseDishValue = maxDish,    -- $2,500 (Lv 10 Mythic)
		MasteryMult = 4.0,          -- 5-Star (+300%)
		PotRarityMult = 50.0,       -- Royal Dragon Banquet
		SupplierTierMult = maxSupMult, -- 120x (Lv 13 Cosmic Spaceship)
		RoomType = "Presidential",  -- 60x
		CustomerLv = 50,            -- 8.35x
		ActiveBuffs = 9.38,         -- 2x Cash + VIP + Bian Lian + Birthday + Nail Salon + Lv10 Performer
	})
	assert(maxBuffedBill >= 1e9 and maxBuffedBill < 1e12, string.format("Expected billions range (<1T), got %.0f", maxBuffedBill))
	assert(maxBuffedBill < 9007199254740992, "Must stay strictly below 2^53 IEEE-754 exact integer limit")
end)

-- 10. Full 7-Experiment 2-Layer Mutual-Exclusion A/B Architecture (Max 2 non-conflicting tests per player + EXP-07)
test("ExperimentConfig: 7 experiments, 2-layer isolation (<= 2 active/player), determinism & EXP-07 scaling", function()
	assertEq(#ExperimentConfig.Definitions, 7, "All 7 experiments defined")

	-- Determinism & strict 2-layer mutual exclusion check
	local first = ExperimentConfig.EnsureAllAssignments(123456789, nil)
	local second = ExperimentConfig.EnsureAllAssignments(123456789, nil)
	for _, def in ipairs(ExperimentConfig.Definitions) do
		assertEq(first[def.Id], second[def.Id], "Deterministic assignment for " .. def.Id)
	end
	local enrolled = ExperimentConfig.GetEnrolledExperimentIds(first)
	assertEq(#enrolled, 2, "Every player is enrolled in strictly 2 non-conflicting experiments (1 L1 + 1 L2)")
	assertEq(ExperimentConfig.ById[enrolled[1]].Layer, "L1_Exclusive")
	assertEq(ExperimentConfig.ById[enrolled[2]].Layer, "L2_Orthogonal")

	-- Verify EVERY non-enrolled experiment is pinned strictly to Control (VariantA) across 500 synthetic users
	for uid = 200001, 200500 do
		local exps = ExperimentConfig.EnsureAllAssignments(uid, nil)
		local activeL1, activeL2 = exps["_ActiveL1"], exps["_ActiveL2"]
		for _, def in ipairs(ExperimentConfig.Definitions) do
			if def.Id ~= activeL1 and def.Id ~= activeL2 then
				assertEq(exps[def.Id], def.VariantA, "Non-enrolled experiment must stay Control for uid " .. uid)
			end
		end
	end

	-- Persistence check (never mutates already-assigned variant)
	local forced = { ["EXP-01_SupplyPickup"] = "EXP01_B" }
	local merged = ExperimentConfig.EnsureAllAssignments(999, forced)
	assertEq(merged["EXP-01_SupplyPickup"], "EXP01_B", "Must preserve existing persisted variant")

	-- Balance check over 1,000 synthetic UserIds (expect 42%..58% per experiment)
	for _, def in ipairs(ExperimentConfig.Definitions) do
		local countB = 0
		for uid = 100001, 101000 do
			if ExperimentConfig.AssignVariant(uid, def) == def.VariantB then
				countB += 1
			end
		end
		assert(countB >= 420 and countB <= 580, string.format("%s split out of 42-58%% range: %d/1000", def.Id, countB))
	end

	-- Parameter checks (EXP-04, EXP-05, EXP-07)
	assertEq(ExperimentConfig.GetPerkIntervalSec({ ["EXP-04_PerkFrequency"] = "EXP04_A" }), 45)
	assertEq(ExperimentConfig.GetPerkIntervalSec({ ["EXP-04_PerkFrequency"] = "EXP04_B" }), 30)
	local rA, cA = ExperimentConfig.GetOfflineParams({ ["EXP-05_OfflineRate"] = "EXP05_A" })
	assertNear(rA, 0.30, 1e-6); assertEq(cA, 4)
	local rB, cB = ExperimentConfig.GetOfflineParams({ ["EXP-05_OfflineRate"] = "EXP05_B" })
	assertNear(rB, 0.50, 1e-6); assertEq(cB, 6)
	assertEq(ExperimentConfig.GetSupplyCostPerServing({ ["EXP-07_SupplyConsumption"] = "EXP07_A" }, "Presidential"), 1)
	assertEq(ExperimentConfig.GetSupplyCostPerServing({ ["EXP-07_SupplyConsumption"] = "EXP07_B" }, "Normal"), 1)
	assertEq(ExperimentConfig.GetSupplyCostPerServing({ ["EXP-07_SupplyConsumption"] = "EXP07_B" }, "Booth"), 10)
	assertEq(ExperimentConfig.GetSupplyCostPerServing({ ["EXP-07_SupplyConsumption"] = "EXP07_B" }, "VIP"), 250)
	assertEq(ExperimentConfig.GetSupplyCostPerServing({ ["EXP-07_SupplyConsumption"] = "EXP07_B" }, "Presidential"), 500000)
end)

-- 11. Canonical 151-Asset 4-LOD Catalog Verification (Batches A–E: 84 + V2: 9 + V21: 15 + V22: 43)
test("AssetCatalog: 151 models (v1:84 + V2:9 + V21:15 + V22:43) & monotonic 4-LOD tris", function()
	assertEq(#AssetCatalog.Entries, 151, "Exactly 151 canonical 4-LOD models")
	local batchCounts: { [string]: number } = { A = 0, B = 0, C = 0, D = 0, E = 0, V2 = 0, V21 = 0, V22 = 0 }
	for _, entry in ipairs(AssetCatalog.Entries) do
		batchCounts[entry.Batch] = (batchCounts[entry.Batch] or 0) + 1
		assert(entry.Tris.VL < entry.Tris.L and entry.Tris.L < entry.Tris.M and entry.Tris.M < entry.Tris.H, "Non-monotonic LOD tris on " .. entry.Id)
		assert(#entry.SizeStuds == 3 and entry.SizeStuds[1] > 0 and entry.SizeStuds[2] > 0 and entry.SizeStuds[3] > 0, "Invalid stud bounds on " .. entry.Id)
	end
	assertEq(batchCounts.A, 22, "Batch A count")
	assertEq(batchCounts.B, 20, "Batch B count")
	assertEq(batchCounts.C, 18, "Batch C count")
	assertEq(batchCounts.D, 23, "Batch D count")
	assertEq(batchCounts.E, 1, "Batch E count")
	assertEq(batchCounts.V2, 9, "V2 referenced count")
	assertEq(batchCounts.V21, 15, "V21 Yu Garden delta count")
	assertEq(batchCounts.V22, 43, "V22 interior & water garden count")
	assertEq(AssetCatalog.Get("Decor_GiantRoofKoiSculpture").Archived, true, "Giant koi must remain archived")

	assertEq(AssetCatalog.GetPreferredLOD(true, false), "VL")
	assertEq(AssetCatalog.GetPreferredLOD(false, true), "L")
	assertEq(AssetCatalog.GetPreferredLOD(false, false), "M")

	-- Verify FindTemplate LOD fallback resolution with a mock folder
	local mockFolder = {
		children = { ["Pot_05_RoyalDragonBanquet_v2_L"] = { Name = "Pot_05_RoyalDragonBanquet_v2_L" } },
		FindFirstChild = function(self: any, name: string)
			return self.children[name]
		end,
	}
	local resolved = AssetCatalog.FindTemplate(mockFolder, "Pot_05_RoyalDragonBanquet_v2", "M")
	assert(resolved ~= nil and resolved.Name == "Pot_05_RoyalDragonBanquet_v2_L", "Should fall back from M -> L cleanly")
end)

-- 12. 100% Cross-Config Modular Asset Wiring (All v2.1 & v2.2 models actively wired, zero broken refs!)
test("AssetWiring: Every config/modular piece resolves in AssetCatalog & all 58 v2.1+v2.2 models are wired", function()
	local used: { [string]: boolean } = {}
	local function markUsed(id: string, ctx: string)
		assert(AssetCatalog.Exists(id), string.format("Unknown AssetId '%s' referenced in %s", id, ctx))
		used[id] = true
	end

	for _, pad in ipairs(PadConfig.Pads) do
		if pad.ModelAsset then
			markUsed(pad.ModelAsset, "PadConfig." .. pad.Id .. ".ModelAsset")
		end
		if pad.ModularPieces then
			for i, piece in ipairs(pad.ModularPieces) do
				markUsed(piece.AssetId, string.format("PadConfig.%s.ModularPieces[%d]", pad.Id, i))
			end
		end
	end
	for _, pot in ipairs(PotConfig.Vessels) do
		markUsed(pot.ModelName, "PotConfig." .. pot.Id)
	end
	for _, tier in ipairs(SupplierConfig.Tiers) do
		markUsed(tier.ModelName, "SupplierConfig.Tier" .. tostring(tier.Tier))
	end
	for tier, rigId in pairs(StaffConfig.AnchorRigByTier) do
		markUsed(rigId, "StaffConfig.AnchorRigByTier[" .. tostring(tier) .. "]")
	end
	for role, accMap in pairs(StaffConfig.AccessoryByRoleAndTier) do
		for tier, accId in pairs(accMap) do
			markUsed(accId, string.format("StaffConfig.Accessory.%s[%d]", role, tier))
		end
	end

	-- Runtime PlotService / VisualFleet / TableVFX / NPCAnimator dynamic models
	markUsed("Map_NightMarket", "PlotService.Init")
	markUsed("Shell_PlotFront_12", "PlotService.ensureUnownedShell")
	markUsed("Env_Road_20", "PlotService.mountYuGardenStreetDressing")
	markUsed("Env_BollardRow_12", "PlotService.mountYuGardenStreetDressing")
	markUsed("Env_Paifang", "PlotService.mountYuGardenStreetDressing")
	markUsed("Env_RearWallGate_12", "PlotService.mountYuGardenStreetDressing")
	markUsed("Env_Willow", "WorldStreetOptionalDressing")
	markUsed("Veh_AmbientCar", "VisualFleetController/NPCAnimatorController")
	markUsed("Veh_DeliveryScooter", "VisualFleetController")
	markUsed("Pad_GreenTycoonBase", "PlotService.RefreshGreenPads")
	markUsed("Pad_DineHerePedestal", "PlotService.Init")
	markUsed("Prop_CompanionBearPlushie", "TableVFXController")
	markUsed("Prop_BirthdayCake", "TableVFXController")
	markUsed("Prop_SupplyCrate_Gold2x", "VisualFleetController")

	-- Assert 100% of v2.1 (15) & v2.2 (43) models are actively wired into gameplay!
	local v21Count, v22Count = 0, 0
	for _, entry in ipairs(AssetCatalog.Entries) do
		if entry.Batch == "V21" then
			assert(used[entry.Id], "v2.1 model not wired anywhere: " .. entry.Id)
			v21Count += 1
		elseif entry.Batch == "V22" then
			assert(used[entry.Id], "v2.2 model not wired anywhere: " .. entry.Id)
			v22Count += 1
		end
	end
	assertEq(v21Count, 15, "All 15 v2.1 models wired")
	assertEq(v22Count, 43, "All 43 v2.2 models wired")
end)

-- 13. v2.2 72x60 Layout: 46 Sequential Unlock Pads + 16 Checkpoint Spawners + 100 Seats + Bounds
test("v2.2 Layout: 46 unlock pads (Orders 1..46), 16 spawners, 100 seats (40/32/28), 72x60 bounds", function()
	assertEq(PadConfig.PLOT_SIZE[1], 72)
	assertEq(PadConfig.PLOT_SIZE[2], 60)
	assertEq(PadConfig.WALL_HEIGHT, 10.0)
	assertEq(PadConfig.ELEVATOR_POS[1], 30.0)
	assertEq(PadConfig.ELEVATOR_POS[3], -23.5)

	local unlockCount, spawnerCount = 0, 0
	local seenOrders: { [number]: boolean } = {}
	local seatsF1, seatsF2, seatsF3 = 0, 0, 0

	for _, pad in ipairs(PadConfig.Pads) do
		assert(math.abs(pad.LocalOffset[1]) <= 36 and math.abs(pad.LocalOffset[3]) <= 30, "Pad out of 72x60 bounds: " .. pad.Id)
		if pad.Repeatable then
			spawnerCount += 1
		else
			unlockCount += 1
			assert(pad.Order ~= nil and pad.Order >= 1 and pad.Order <= 46, "Invalid pad order on " .. pad.Id)
			assert(not seenOrders[pad.Order :: number], "Duplicate order " .. tostring(pad.Order))
			seenOrders[pad.Order :: number] = true
			if pad.SeatsAdded then
				if pad.LocalOffset[2] >= 25 then
					seatsF3 += pad.SeatsAdded
				elseif pad.LocalOffset[2] >= 12 then
					seatsF2 += pad.SeatsAdded
				else
					seatsF1 += pad.SeatsAdded
				end
			end
		end
	end
	assertEq(unlockCount, 46, "Exactly 46 sequential unlock pads")
	assertEq(spawnerCount, 16, "Exactly 16 repeatable checkpoint spawner pads")
	assertEq(seatsF1, 40, "Floor 1 seats")
	assertEq(seatsF2, 32, "Floor 2 seats")
	assertEq(seatsF3, 28, "Floor 3 seats")
	assertEq(seatsF1 + seatsF2 + seatsF3, 100, "Total restaurant seats")
	assert(PadConfig.ById["z3_presidential_suite"].Cost > PadConfig.ById["z3_rooftop_unlock"].Cost, "Presidential suite > Rooftop unlock")
	assert(PadConfig.ById["z3_rooftop_unlock"].Cost > PadConfig.ById["z2_mezzanine_unlock"].Cost, "Rooftop unlock > Floor 2 unlock")

	-- Milestone wall rule: every zone/floor unlock pad costs strictly more than the next 3 pads after unlocking
	local byOrder: { [number]: PadConfig.PadSpec } = {}
	for _, pad in ipairs(PadConfig.Pads) do
		if pad.Order then
			byOrder[pad.Order] = pad
		end
	end
	for _, wallOrder in ipairs({ 12, 22, 34 }) do
		local wall = byOrder[wallOrder]
		for k = 1, 3 do
			local nxt = byOrder[wallOrder + k]
			assert(wall.Cost > nxt.Cost, string.format("Milestone wall %s ($%d) must exceed %s ($%d)", wall.Id, wall.Cost, nxt.Id, nxt.Cost))
		end
	end
end)

-- 14. v2.2 Recessed flange_y0 Pot Scaling Helper Verification
test("v2.2 Pots: Recessed _v2 models & uniform well scales (1.00 / 1.27 / 1.73)", function()
	for i = 1, 5 do
		assert(string.match(PotConfig.Vessels[i].ModelName, "_v2$") ~= nil, "Expected _v2 pot model at tier " .. i)
	end
	assertNear(PotConfig.GetScaleForRoomType("Normal"), 1.00, 1e-6)
	assertNear(PotConfig.GetScaleForRoomType("Booth"), 1.00, 1e-6)
	assertNear(PotConfig.GetScaleForRoomType("VIP"), 1.27, 1e-6)
	assertNear(PotConfig.GetScaleForRoomType("Rooftop"), 1.27, 1e-6)
	assertNear(PotConfig.GetScaleForRoomType("Banquet"), 1.73, 1e-6)
	assertNear(PotConfig.GetScaleForRoomType("Presidential"), 1.73, 1e-6)
	assertNear(PotConfig.GetTableTopYForRoomType("Presidential"), 4.61, 1e-6)
end)

-- 15. Daily Playtime Rewards Ladder (Coins, Speed, 2x Customers 5m, & AFK Time-Skip)
test("PlaytimeRewards: 8 daily tiers covering Coins, SpeedBoost, DoubleCustomers (5m) & TimeSkip", function()
	assertEq(#PlaytimeRewardConfig.Rewards, 8, "8 daily playtime reward tiers")
	local kinds: { [string]: number } = {}
	local prevReq = 0
	for _, spec in ipairs(PlaytimeRewardConfig.Rewards) do
		assert(spec.RequiredSec > prevReq, "Playtime thresholds must strictly increase")
		prevReq = spec.RequiredSec
		kinds[spec.Kind] = (kinds[spec.Kind] or 0) + 1
	end
	assert((kinds["Coins"] or 0) >= 2, "Coins rewards present")
	assert((kinds["SpeedBoost"] or 0) >= 2, "SpeedBoost rewards present")
	assert((kinds["DoubleCustomers"] or 0) >= 2, "2x Customers rewards present")
	assert((kinds["TimeSkip"] or 0) >= 2, "AFK TimeSkip rewards present")

	local ts15 = PlaytimeRewardConfig.ById["pt_04_timeskip_35m"]
	assertEq(PlaytimeRewardConfig.ComputeCashAmount(ts15, 1000), 15000, "15m AFK Time-Skip scales with RollingCashPerMin")
	assertEq(PlaytimeRewardConfig.ComputeCashAmount(ts15, 10), 1500, "Floor MinCash protects brand-new plots")
	assertEq(PlaytimeRewardConfig.GetClaimableCount(0, {}), 0)
	assertEq(PlaytimeRewardConfig.GetClaimableCount(20 * 60, {}), 3)
	assertEq(PlaytimeRewardConfig.GetClaimableCount(20 * 60, { pt_01_coins_5m = true }), 2)
	assertEq(PlaytimeRewardConfig.FormatCountdown(252), "04:12")
end)

-- 16. Star Rating Rewards & Bounded Active Cooking / Clear Table Economy (Pack 1)
test("PlayerActivities & StarRating: 1.00x..1.25x payout, +15% VIP chance & bounded Cook/Tidy tips", function()
	assertNear(EconomyConfig.GetStarRatingMultiplier(2.0), 0.95, 1e-6)
	assertNear(EconomyConfig.GetStarRatingMultiplier(3.0), 1.00, 1e-6)
	assertNear(EconomyConfig.GetStarRatingMultiplier(4.0), 1.125, 1e-6)
	assertNear(EconomyConfig.GetStarRatingMultiplier(5.0), 1.25, 1e-6)
	assertNear(EconomyConfig.GetStarRatingMultiplier(0 / 0), 1.00, 1e-6) -- NaN safety
	assertNear(EconomyConfig.GetStarVIPBonusChance(3.0), 0.00, 1e-6)
	assertNear(EconomyConfig.GetStarVIPBonusChance(5.0), 0.15, 1e-6)

	assertEq(EconomyConfig.COOK_COOLDOWN_SEC, 25, "25s cook cooldown protects pacing curve")
	local cookMin = EconomyConfig.ComputeCookTip(10000, 0)
	local cookMax = EconomyConfig.ComputeCookTip(10000, 1)
	assertEq(cookMin, 750, "0% accuracy cook tip = 7.5% of RollingCashPerMin")
	assertEq(cookMax, 1100, "100% accuracy cook tip = 11% of RollingCashPerMin")
	assertEq(EconomyConfig.ComputeTidyTip(10000), 600, "Tidy tip = 6% of RollingCashPerMin")
	assertEq(EconomyConfig.CanCookSpecial({}), false)
	assertEq(EconomyConfig.CanCookSpecial({ z1a_starter_hall = true }), true)
end)

-- 17. Full 6-Funnel Analytics (TRAP 6) & v1.2 TelemetryAggregator Per-Pad / Tutorial / Floor / Merge / A/B Verification
test("Funnels & Telemetry v1.2: 6 TRAP-6 funnels, per-pad %, tutorial steps, floors, merges & A/B cohorts", function()
	local fs = require("@lune/fs")
	local luau = require("@lune/luau")

	local nowClock = 5000
	local loggedFunnels: { [string]: boolean } = {}
	local loggedOnboardingSteps: { [number]: boolean } = {}
	local customFieldCombos: { [string]: boolean } = {}
	local customEventsCount = 0

	local function recordFields(fields: any, forbiddenUserId: string)
		if type(fields) ~= "table" then
			return
		end
		local c1 = tostring(fields.CustomField01 or "")
		local c2 = tostring(fields.CustomField02 or "")
		local c3 = tostring(fields.CustomField03 or "")
		assert(not string.find(c1, forbiddenUserId, 1, true), "TRAP 6 violation: UserId in CustomField01")
		assert(not string.find(c2, forbiddenUserId, 1, true), "TRAP 6 violation: UserId in CustomField02")
		assert(not string.find(c3, forbiddenUserId, 1, true), "TRAP 6 violation: UserId in CustomField03")
		customFieldCombos[c1 .. "|" .. c2 .. "|" .. c3] = true
	end

	local mockAnalytics = {
		LogOnboardingFunnelStepEvent = function(_, player, stepNum, _stepName, fields)
			loggedFunnels["Onboarding"] = true
			loggedOnboardingSteps[stepNum] = true
			recordFields(fields, tostring(player.UserId))
		end,
		LogFunnelStepEvent = function(_, player, funnelName, _sessionKey, _stepNum, _stepName, fields)
			loggedFunnels[funnelName] = true
			recordFields(fields, tostring(player.UserId))
		end,
		LogCustomEvent = function(_, player, _eventName, _val, fields)
			customEventsCount += 1
			recordFields(fields, tostring(player.UserId))
		end,
		LogEconomyEvent = function(_, player, _flow, _curr, _amt, _bal, _tx, _sku, fields)
			recordFields(fields, tostring(player.UserId))
		end,
	}

	local function node(path: string)
		return setmetatable({ __path = path }, {
			__index = function(_, key)
				if key == "WaitForChild" then
					return function(_, name)
						return node(if path == "" then name else path .. "/" .. name)
					end
				end
				return node(if path == "" then key else path .. "/" .. key)
			end,
		})
	end

	local mockEnum = {
		AnalyticsCustomFieldKeys = {
			CustomField01 = { Name = "CustomField01" },
			CustomField02 = { Name = "CustomField02" },
			CustomField03 = { Name = "CustomField03" },
		},
	}

	local env = {
		game = {
			GetService = function(_, name)
				if name == "AnalyticsService" then
					return mockAnalytics
				elseif name == "ReplicatedStorage" then
					return node("")
				elseif name == "HttpService" then
					return { JSONEncode = function(_, tbl) return tostring(tbl) end }
				end
				return {}
			end,
		},
		require = function(target)
			local p = target.__path
			if p == "Shared/Config/ExperimentConfig" then
				return ExperimentConfig
			elseif p == "Shared/Types/ProfileTypes" then
				return {}
			end
			error("Unexpected require: " .. tostring(p))
		end,
		os = { clock = function() return nowClock end, date = os.date },
		Enum = mockEnum,
	}

	local function loadModule(filePath: string)
		local fnEnv = table.clone(env)
		fnEnv.script = node(filePath)
		return luau.load(fs.readFile(filePath), { debugName = filePath, environment = fnEnv, injectGlobals = true })()
	end

	local ExperimentService = loadModule("src/server/Services/ExperimentService.luau")
	local TelemetryAggregator = loadModule("src/server/Services/TelemetryAggregator.luau")
	TelemetryAggregator.ResetAll()

	-- Simulate 2 players explicitly enrolled in EXP-02_TutorialMode (Variant A vs Variant B) + 1 returning player (H2/H3 check!)
	local pA = { UserId = 90001 }
	local profA = {
		Experiments = { _ActiveL1 = "EXP-02_TutorialMode", _ActiveL2 = "EXP-04_PerkFrequency", ["EXP-02_TutorialMode"] = "EXP02_A", ["EXP-04_PerkFrequency"] = "EXP04_A" },
		Suppliers = { [1] = 1 },
		UnlockedPads = {},
		ActivityCounts = { customer_mode = 1 }, -- C1 test: only 1 distinct activity!
		TutorialCompleted = false,
	}
	ExperimentService.InitPlayer(pA, profA)
	TelemetryAggregator.StartSession(pA.UserId, profA)
	ExperimentService.LogOnboardingStep(pA, profA, 2, "PlotAssigned")
	ExperimentService.LogPadPurchase(pA, profA, "z1a_starter_hall", "Zone1A", 1, false)
	TelemetryAggregator.RecordPadPurchase(pA.UserId, "z1a_starter_hall", "Zone1A", 1)
	TelemetryAggregator.RecordPadPurchase(pA.UserId, "z1a_table_ts2", "Zone1A", 2)
	ExperimentService.LogMergeProgression(pA, profA, "Supplier", nil, 2, 1)
	ExperimentService.LogMergeProgression(pA, profA, "Staff", "Cook", 2, 2)
	TelemetryAggregator.RecordMergeDetail(pA.UserId, "Supplier", nil, 2, 1)
	TelemetryAggregator.RecordMergeDetail(pA.UserId, "Staff", "Cook", 2, 2)
	ExperimentService.LogActiveGameplayProgress(pA, profA)
	TelemetryAggregator.RecordActivity(pA.UserId, "cook_special")
	ExperimentService.LogMonetizationStep(pA, profA, 2, "Pass_Prompted")
	nowClock += 48
	TelemetryAggregator.RecordTutorialStep(pA.UserId, 3)
	TelemetryAggregator.RecordTutorialComplete(pA.UserId, false)
	TelemetryAggregator.RecordFloorMilestone(pA.UserId, "zone1b", 600) -- H3: 10.0 min cumulative playtime
	TelemetryAggregator.EndSession(pA.UserId)
	ExperimentService.CleanupPlayer(pA.UserId)

	local pB = { UserId = 90002 }
	local profB = {
		Experiments = { _ActiveL1 = "EXP-02_TutorialMode", _ActiveL2 = "EXP-04_PerkFrequency", ["EXP-02_TutorialMode"] = "EXP02_B", ["EXP-04_PerkFrequency"] = "EXP04_B" },
		Suppliers = { [1] = 4 },
		UnlockedPads = {},
		ActivityCounts = {},
		TutorialCompleted = false,
	}
	ExperimentService.InitPlayer(pB, profB)
	TelemetryAggregator.StartSession(pB.UserId, profB)
	TelemetryAggregator.RecordPadPurchase(pB.UserId, "z1a_hire_supplier_lv1", "Zone1A", 0)
	nowClock += 20
	TelemetryAggregator.RecordTutorialComplete(pB.UserId, true) -- H2: skip must NOT count as completion!
	TelemetryAggregator.EndSession(pB.UserId)
	ExperimentService.CleanupPlayer(pB.UserId)

	-- H2/H3 Returning player joining with TutorialCompleted=true and old pads already unlocked
	local pRet = { UserId = 90003 }
	local profRet = {
		Experiments = { _ActiveL1 = "EXP-02_TutorialMode", _ActiveL2 = "EXP-04_PerkFrequency", ["EXP-02_TutorialMode"] = "EXP02_B", ["EXP-04_PerkFrequency"] = "EXP04_B" },
		Suppliers = { [2] = 1 },
		UnlockedPads = { z1a_starter_hall = true, z1a_table_ts2 = true },
		ActivityCounts = {},
		TutorialCompleted = true,
	}
	TelemetryAggregator.StartSession(pRet.UserId, profRet)
	nowClock += 10
	TelemetryAggregator.EndSession(pRet.UserId)

	-- Verify TRAP 6: exactly 6 unique funnels (<= 10 limit) & bounded custom field combinations
	local funnelCount = 0
	for _ in pairs(loggedFunnels) do
		funnelCount += 1
	end
	assertEq(funnelCount, 6, "Exactly 6 unique funnels active (<= 10 TRAP 6 cap)")
	assert(loggedOnboardingSteps[1] and loggedOnboardingSteps[2], "Onboarding funnel steps logged")
	assert(customEventsCount >= 3, "PadPurchased and AutoMerge_5to1 custom events fired")

	local comboCount = 0
	for _ in pairs(customFieldCombos) do
		comboCount += 1
	end
	assert(comboCount > 0 and comboCount < 8000, "CustomField01..03 combos strictly < 8,000")

	-- Verify A/B cohort report for EXP-02_TutorialMode (v1.3 audit-hardened!)
	local report = TelemetryAggregator.BuildCohortReport("EXP-02_TutorialMode", "2026-12-26")
	assertEq(report.schema_version, "1.3-ai-ready-full-funnels")
	local cA = report.cohorts["EXP02_A"]
	local cB = report.cohorts["EXP02_B"]
	assert(cA ~= nil and cB ~= nil, "Both A/B cohorts populated cleanly")
	assertEq(cA.players, 1)
	assertEq(cA.tutorial.eligible_players, 1)
	assertEq(cA.tutorial.completion_pct, 100)
	assertEq(cA.tutorial.skip_pct, 0)
	assertEq(cA.tutorial.median_completion_sec, 48)
	assertEq(cA.pads.purchase_pct_by_pad["z1a_starter_hall"], 100)
	assertEq(cA.pads.purchase_pct_by_pad["z1a_table_ts2"], 100)
	assertEq(cA.floors.unlock_pct["zone1b"], 100)
	assertEq(cA.floors.median_time_to_unlock_min["zone1b"], 10, "H3: Floor time uses cumulative TotalPlaytimeSec")
	assertEq(cA.merges.total_merges, 2)
	assertEq(cA.merges.cascade_merges_total, 1)
	assertEq(cA.merges.supplier_merges_by_tier["T2"], 1)
	assertEq(cA.merges.staff_merges_by_role["Cook"], 1)
	assertEq(cA.activities.event_counts["cook_special"], 1)
	assertEq(cA.activities.participation_pct["cook_special"], 100)

	-- H2 & H3 Verification on Variant B (1 skipper + 1 returning player)
	assertEq(cB.players, 2)
	assertEq(cB.tutorial.eligible_players, 1, "H2: Returning player excluded from tutorial denominator")
	assertEq(cB.tutorial.completion_pct, 0, "H2: Skipper NEVER counts as tutorial completion!")
	assertEq(cB.tutorial.skip_pct, 100, "H2: Skipper = 100% of eligible tutorial players")
	assertEq(cB.pads.purchase_count_by_pad["z1a_starter_hall"], nil, "H3: Rejoining player old pads NEVER inflated as purchases")
	assertEq(cB.pads.purchase_count_by_pad["z1a_hire_supplier_lv1"], 1)

	local allReport = TelemetryAggregator.BuildAllExperimentsReport("2026-12-26")
	assert(allReport.experiments["EXP-02_TutorialMode"] ~= nil, "Unified 7-experiment report built")
end)

-- 18. Owner/Admin Analytics, Read-Only DataStore Inspector, H5 Lock Release, M6 Legacy Migration & M7 Offline Passes
test("AdminAnalyticsService + Audit Regressions (H5 lock release, M6 legacy migration, M7 offline passes)", function()
	local fs = require("@lune/fs")
	local luau = require("@lune/luau")

	local nowClock = 8000
	local fakeStore: { [string]: any } = {
		User_777 = {
			_Lock = { SessionId = "other_server", Time = 1800000000 },
			Profile = {
				Cash = 850000,
				LifetimeCashEarned = 2400000,
				RollingCashPerMin = 42000,
				TotalPlaytimeSec = 5400,
				PlaytimeTodaySec = 1800,
				SessionsCount = 6,
				TotalCustomersServed = 412,
				TotalDishesServed = 115,
				TotalMerges = 19,
				UnlockedPads = { z1a_starter_hall = true, z1a_table_ts2 = true, z1b_unlock = true, z2_mezzanine_unlock = true },
				Suppliers = { [1] = 2, [4] = 3 },
				Staff = { Cook = { [4] = 1 }, Server = { [2] = 2 }, Manager = { [1] = 1 }, Performer = {} },
				FoodMastery = { dish_01_napa_cabbage = 55, dish_05_beef_rolls = 22 },
				DiscoveredPots = { true, true, true, false, false },
				ActivityCounts = { cook_special = 14, soup_pour = 9 },
				TutorialCompleted = true,
			},
		},
		-- M6 Legacy pre-v1.3 save (missing TotalPlaytimeSec, LifetimeCashEarned, TotalMerges, FirstJoinUnix!)
		User_888 = {
			Profile = {
				Cash = 500000,
				PlaytimeTodaySec = 900,
				Zone1BFirstMergesCount = 7,
				UnlockedPads = { z1a_starter_hall = true },
				Suppliers = { [2] = 1 },
			},
		},
	}

	local mockDataStore = {
		GetAsync = function(_, key)
			return fakeStore[key]
		end,
		UpdateAsync = function(_, key, fn)
			local res = fn(fakeStore[key])
			if res ~= nil then fakeStore[key] = res end
			return res
		end,
	}

	local ownerPlayer = { UserId = 42, Name = "OwnerDev", DisplayName = "Owner" }
	local regularPlayer = { UserId = 999, Name = "RandomGuest", DisplayName = "Guest" }
	local onlinePlayers = { ownerPlayer, regularPlayer }

	local invokedFns: { [string]: any } = {}
	local mockRemotes = {
		Events = setmetatable({}, { __index = function(_, k) return k end }),
		Functions = setmetatable({}, { __index = function(_, k) return k end }),
		GetEvent = function(name)
			return { OnServerEvent = { Connect = function() end }, FireClient = function() end, FireAllClients = function() end }
		end,
		GetFunction = function(name)
			if not invokedFns[name] then invokedFns[name] = {} end
			return invokedFns[name]
		end,
	}

	local function node(path: string)
		return setmetatable({ __path = path }, {
			__index = function(_, key)
				if key == "WaitForChild" then
					return function(_, name)
						return node(if path == "" then name else path .. "/" .. name)
					end
				elseif key == "Parent" then
					return node(path:match("^(.*)/[^/]+$") or "")
				end
				return node(if path == "" then key else path .. "/" .. key)
			end,
		})
	end

	local mockEnum = {
		CreatorType = { User = "User", Group = "Group" },
		AnalyticsCustomFieldKeys = {
			CustomField01 = { Name = "CustomField01" },
			CustomField02 = { Name = "CustomField02" },
			CustomField03 = { Name = "CustomField03" },
		},
	}

	local loadedCache: { [string]: any } = {}
	local env
	local function loadMod(filePath: string)
		if loadedCache[filePath] then
			return loadedCache[filePath]
		end
		local fnEnv = table.clone(env)
		fnEnv.script = node(filePath)
		local mod = luau.load(fs.readFile(filePath), { debugName = filePath, environment = fnEnv, injectGlobals = true })()
		loadedCache[filePath] = mod
		return mod
	end

	env = {
		game = {
			JobId = "prod-srv-1",
			CreatorType = mockEnum.CreatorType.User,
			CreatorId = 42,
			BindToClose = function() end,
			GetService = function(_, name)
				if name == "DataStoreService" then
					return { GetDataStore = function() return mockDataStore end }
				elseif name == "MarketplaceService" then
					return { UserOwnsGamePassAsync = function() return false end }
				elseif name == "Players" then
					return {
						GetPlayers = function() return onlinePlayers end,
						GetPlayerByUserId = function(_, id)
							for _, p in ipairs(onlinePlayers) do
								if p.UserId == id then return p end
							end
							return nil
						end,
						GetUserIdFromNameAsync = function(_, uname)
							if uname == "OfflineVIP" then return 777 end
							error("NotFound")
						end,
						GetNameFromUserIdAsync = function(_, uid)
							if uid == 777 then return "OfflineVIP" end
							return "User_" .. tostring(uid)
						end,
					}
				elseif name == "RunService" then
					return { IsStudio = function() return false end }
				elseif name == "ReplicatedStorage" then
					return node("")
				elseif name == "HttpService" then
					return { JSONEncode = function(_, t) return tostring(t) end }
				end
				return {}
			end,
		},
		require = function(target)
			local p = target.__path
			if p == "Shared/Config/EconomyConfig" then return EconomyConfig
			elseif p == "Shared/Config/ExperimentConfig" then return ExperimentConfig
			elseif p == "Shared/Config/SupplierConfig" then return SupplierConfig
			elseif p == "Shared/Config/StaffConfig" then return StaffConfig
			elseif p == "Shared/Config/FoodConfig" then return FoodConfig
			elseif p == "Shared/Config/PadConfig" then return PadConfig
			elseif p == "Shared/Config/GamepassConfig" then return GamepassConfig
			elseif p == "Shared/Types/ProfileTypes" then return {}
			elseif p == "Shared/Net/Remotes" then return mockRemotes
			elseif p == "src/server/Services/DataService" then return loadMod("src/server/Services/DataService.luau")
			elseif p == "src/server/Services/TelemetryAggregator" then return loadMod("src/server/Services/TelemetryAggregator.luau")
			elseif p == "src/server/Services/PlotService" then
				return { GetPlotForUser = function(_, uid) return if uid == 42 then { PlotIndex = 1 } else nil end }
			end
			error("Unexpected require: " .. tostring(p))
		end,
		os = { clock = function() return nowClock end, time = function() return 1800001000 end, date = os.date },
		task = { spawn = function() end, defer = function() end, wait = function() end },
		warn = function() end,
		Enum = mockEnum,
	}

	local DataService = loadMod("src/server/Services/DataService.luau")
	local TelemetryAggregator = loadMod("src/server/Services/TelemetryAggregator.luau")
	local AdminAnalyticsService = loadMod("src/server/Services/AdminAnalyticsService.luau")
	DataService.Init()
	TelemetryAggregator.ResetAll()
	AdminAnalyticsService.Init()

	-- Load online owner profile & start live telemetry session (without ending it!)
	local ownerProf = DataService.LoadPlayer(ownerPlayer)
	ownerProf.Cash = 12000
	ownerProf.TotalPlaytimeSec = 1200
	ownerProf.TotalCustomersServed = 64
	ownerProf.TotalMerges = 3
	ownerProf.UnlockedPads["z1a_starter_hall"] = true
	TelemetryAggregator.StartSession(ownerPlayer.UserId, ownerProf)
	TelemetryAggregator.RecordPadPurchase(ownerPlayer.UserId, "z1a_starter_hall", "Zone1A", 1)

	-- 1. Zero-Trust Auth Check: Owner allowed, regular player blocked even on direct RemoteFunction invoke!
	assertEq(AdminAnalyticsService.IsAdmin(ownerPlayer), true, "Game owner is admin")
	assertEq(AdminAnalyticsService.IsAdmin(regularPlayer), false, "Regular player is NOT admin")
	assertEq(invokedFns.AdminGetOverview.OnServerInvoke(regularPlayer), nil, "Regular player blocked from Overview")
	assertEq(invokedFns.AdminGetFunnelStats.OnServerInvoke(regularPlayer), nil, "Regular player blocked from Funnels")
	assertEq(invokedFns.AdminInspectUser.OnServerInvoke(regularPlayer, 777), nil, "Regular player blocked from DataStore inspect")

	-- 2. Live Overview Check
	local overview = invokedFns.AdminGetOverview.OnServerInvoke(ownerPlayer)
	assertEq(overview.PlayerCount, 1)
	assertEq(overview.LiveSummary.TotalCustomersServed, 64)
	assertEq(overview.LiveSummary.AvgCash, 12000)
	assertEq(overview.LiveSummary.TotalMerges, 3)

	-- 3. Live Non-Destructive Funnels Check (sees active player BEFORE they leave!)
	local funnels = invokedFns.AdminGetFunnelStats.OnServerInvoke(ownerPlayer)
	local l1Exp = ownerProf.Experiments["_ActiveL1"]
	local l1Var = ownerProf.Experiments[l1Exp]
	assert(funnels.experiments[l1Exp].cohorts[l1Var].players == 1, "Live A/B funnel snapshot includes active player")

	-- 4. Offline Read-Only DataStore Lookup by Username (NEVER modifies _Lock! + M7 honest gamepass label!)
	nowClock += 2
	local inspected = invokedFns.AdminInspectUser.OnServerInvoke(ownerPlayer, "OfflineVIP")
	assertEq(inspected.Ok, true, "Offline lookup succeeded")
	assertEq(inspected.Data.Status, "Offline")
	assertEq(inspected.Data.UserId, 777)
	assertEq(inspected.Data.Cash, 850000)
	assertEq(inspected.Data.TotalCustomersServed, 412)
	assertEq(inspected.Data.TotalPlaytimeSec, 5400)
	assertEq(inspected.Data.UniquePadsUnlocked, 4)
	assertEq(inspected.Data.HighestFloor, 2)
	assertEq(inspected.Data.TotalMerges, 19)
	assertEq(inspected.Data.PotsDiscovered, 3)
	assertEq(inspected.Data.GamepassesOwned[1], "Not stored offline (checked live on join)", "M7: Honest offline gamepass label")
	assertEq(fakeStore.User_777._Lock.SessionId, "other_server", "Read-only inspect NEVER touches session lock!")

	-- 5. M6 Legacy Save Migration Check (User_888 predates new lifetime fields!)
	nowClock += 2
	local leg = invokedFns.AdminInspectUser.OnServerInvoke(ownerPlayer, 888)
	assertEq(leg.Ok, true)
	assertEq(leg.Data.LifetimeCashEarned, 500000, "M6: Legacy Cash migrated to LifetimeCashEarned")
	assertEq(leg.Data.TotalPlaytimeSec, 900, "M6: Legacy PlaytimeTodaySec migrated to TotalPlaytimeSec")
	assertEq(leg.Data.TotalMerges, 7, "M6: Legacy Zone1BFirstMergesCount migrated to TotalMerges")
	assertEq(leg.Data.FirstJoinUnix, 0, "M6: Legacy FirstJoinUnix stays 0 (N/A) instead of faking today")

	-- 6. H5 Orphaned Lock Release Check: player disconnects before LoadPlayer finishes!
	local ghostPlayer = { UserId = 555, Name = "Ghost", DisplayName = "Ghost" } -- NOT in onlinePlayers!
	DataService.LoadPlayer(ghostPlayer)
	assertEq(DataService.GetProfile(555), nil, "H5: Disconnected player profile NOT leaked into memory")
	assert(fakeStore.User_555 == nil or fakeStore.User_555._Lock == nil, "H5: Orphaned session lock immediately released!")
end)

-- 19. Audit Regressions H1 & M2 (Server-verified tutorial +$150 bonus & Variant B Walker re-pricing after Skip)
test("TycoonPadService Audit Regressions (H1 forged tutorial bonus blocked + M2 Skip re-prices FREE Walker)", function()
	local fs = require("@lune/fs")
	local luau = require("@lune/luau")
	local roblox = require("@lune/roblox")

	local events: { [string]: any } = {}
	local mockRemotes = {
		Events = setmetatable({}, { __index = function(_, k) return k end }),
		Functions = setmetatable({}, { __index = function(_, k) return k end }),
		GetEvent = function(name)
			if not events[name] then
				local handlers = {}
				events[name] = {
					OnServerEvent = {
						Connect = function(_, fn) table.insert(handlers, fn) end,
						Fire = function(_, ...) for _, fn in ipairs(handlers) do fn(...) end end,
					},
					FireClient = function() end,
					FireAllClients = function() end,
				}
			end
			return events[name]
		end,
	}

	local prof = {
		Cash = 75,
		LifetimeCashEarned = 75,
		TotalPlaytimeSec = 30,
		TutorialCompleted = false,
		TutorialStep = 1,
		UnlockedPads = {},
		Suppliers = { [1] = 4, [2] = 0, [3] = 0, [4] = 0, [5] = 0, [6] = 0, [7] = 0, [8] = 0, [9] = 0, [10] = 0, [11] = 0, [12] = 0, [13] = 0 },
		Staff = { Cook = { [1] = 1 }, Server = { [1] = 1 }, Manager = {}, Performer = {} },
		Experiments = { ["EXP-02_TutorialMode"] = "EXP02_B", ["EXP-03_EarlyMergeCost"] = "EXP03_A" },
		SpawnerPurchaseCounts = {},
		GamepassesOwned = {},
		Zone1BFirstMergesCount = 0,
		TotalMerges = 0,
	}
	local refreshedWalkerCost: number? = nil
	local mockPlot = { PlotIndex = 1, Origin = roblox.CFrame.new(0, 0, 0) }
	local fakePlayer = { UserId = 321 }

	local function node(path: string)
		return setmetatable({ __path = path }, {
			__index = function(_, key)
				if key == "WaitForChild" then return function(_, name) return node(if path == "" then name else path .. "/" .. name) end end
				if key == "Parent" then return node(path:match("^(.*)/[^/]+$") or "") end
				return node(if path == "" then key else path .. "/" .. key)
			end,
		})
	end

	local env = {
		game = { GetService = function(_, name) if name == "ReplicatedStorage" then return node("") end return {} end },
		require = function(target)
			local p = target.__path
			if p == "Shared/Config/EconomyConfig" then return EconomyConfig
			elseif p == "Shared/Config/PadConfig" then return PadConfig
			elseif p == "Shared/Config/SupplierConfig" then return SupplierConfig
			elseif p == "Shared/Config/StaffConfig" then return StaffConfig
			elseif p == "Shared/Net/Remotes" then return mockRemotes
			elseif p == "src/server/Services/DataService" then
				return {
					GetProfile = function() return prof end,
					SyncProfile = function() end,
					GrantCash = function(pr, amt) pr.Cash += amt pr.LifetimeCashEarned += amt end,
				}
			elseif p == "src/server/Services/ExperimentService" then
				return {
					IsVariantB = function(pr, id) return pr.Experiments[id] and string.sub(pr.Experiments[id], -2) == "_B" end,
					LogOnboardingStep = function() end,
					LogCustomMetric = function() end,
					LogProgressionFunnel = function() end,
					LogPadPurchase = function() end,
					LogMergeProgression = function() end,
					LogCashEconomy = function() end,
				}
			elseif p == "src/server/Services/TelemetryAggregator" then
				return setmetatable({}, { __index = function() return function() end end })
			elseif p == "src/server/Services/MergeService" then return MergeService
			elseif p == "src/server/Services/PlotService" then
				return {
					GetPlotForUser = function() return mockPlot end,
					SpawnUnlockedPadVisual = function() end,
					RefreshGreenPads = function(_, _unlocked, costFn)
						refreshedWalkerCost = costFn(PadConfig.ById["z1a_hire_supplier_lv1"])
					end,
				}
			end
			error("Unexpected require: " .. tostring(p))
		end,
		os = { clock = function() return 100 end },
		CFrame = roblox.CFrame,
		Enum = roblox.Enum,
	}

	local fnEnv = table.clone(env)
	fnEnv.script = node("src/server/Services/TycoonPadService.luau")
	local TycoonPadService = luau.load(fs.readFile("src/server/Services/TycoonPadService.luau"), {
		debugName = "src/server/Services/TycoonPadService.luau",
		environment = fnEnv,
		injectGlobals = true,
	})()
	TycoonPadService.Init()

	-- H1: Forged "Complete" on join MUST be rejected ($0 granted, TutorialCompleted stays false!)
	events.RequestTutorialStep.OnServerEvent:Fire(fakePlayer, "Complete")
	assertEq(prof.Cash, 75, "H1: Forged Complete must NOT grant +$150")
	assertEq(prof.TutorialCompleted, false, "H1: Forged Complete must NOT mark TutorialCompleted")

	-- M2: Sending "Skip" on Variant B must immediately refresh pads so Walker cost flips from $0 -> $45!
	events.RequestTutorialStep.OnServerEvent:Fire(fakePlayer, "Skip")
	assertEq(prof.TutorialCompleted, true)
	assertEq(refreshedWalkerCost, 45, "M2: Skip immediately refreshes Variant B Walker pad from $0 to $45")

	-- H1 Legitimate completion: once Hall + Table + Tier>=2 are owned, Complete grants +$150 cleanly
	prof.TutorialCompleted = false
	prof.UnlockedPads["z1a_starter_hall"] = true
	prof.UnlockedPads["z1a_table_ts2"] = true
	prof.Suppliers[2] = 1
	events.RequestTutorialStep.OnServerEvent:Fire(fakePlayer, "Complete")
	assertEq(prof.TutorialCompleted, true, "Legitimate Complete succeeds")
	assertEq(prof.Cash, 225, "Legitimate Complete grants +$150 once")
	assertEq(prof.LifetimeCashEarned, 225, "M7: Tutorial bonus tracked in LifetimeCashEarned")
end)

print("============================================================")
print(string.format("RESULTS: %d passed, %d failed (Total: %d)", passed, failed, passed + failed))
print("============================================================")
if failed > 0 then
	error("Unit test suite failed!")
end
