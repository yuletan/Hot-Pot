--!strict
-- 7-Experiment 2-Layer Mutual-Exclusion A/B Testing Architecture + Deterministic FNV-1a Bucketing
-- Rules Enforced:
--   * Each player is enrolled in AT MOST 2 non-conflicting experiments (1 from L1_Exclusive + 1 from L2_Orthogonal).
--   * All non-enrolled experiments are cleanly held at Control (VariantA) so tests never confound each other.
--   * Layer 1 (Exclusive Onboarding & Supply Loop — 1 per player): EXP-01, EXP-02, EXP-03, EXP-07
--   * Layer 2 (Orthogonal Mid/Late-Game — 1 per player):          EXP-04, EXP-05, EXP-06

local ExperimentConfig = {}

export type ExperimentLayer = "L1_Exclusive" | "L2_Orthogonal"

export type ExperimentDef = {
	Id: string,
	ShortKey: string,
	Layer: ExperimentLayer,
	Salt: string,
	VariantA: string,
	VariantB: string,
	SplitRatioB: number, -- 0.50 = 50/50 split among enrolled players
	Active: boolean,
}

ExperimentConfig.Definitions = {
	-- ==================== LAYER 1: EXCLUSIVE ONBOARDING & SUPPLY LOOP (1 PER PLAYER) ====================
	{
		Id = "EXP-01_SupplyPickup",
		ShortKey = "EXP01",
		Layer = "L1_Exclusive",
		Salt = "hotpot_exp01_supply_v1",
		VariantA = "EXP01_A", -- Manual Stand-to-Collect before Zone 1B Conveyor
		VariantB = "EXP01_B", -- Slow NPC Hauler (true 20% speed bit-by-bit)
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-02_TutorialMode",
		ShortKey = "EXP02",
		Layer = "L1_Exclusive",
		Salt = "hotpot_exp02_tutorial_v1",
		VariantA = "EXP02_A", -- Simple (30s: Starter Pad -> Cashier -> First 5->1 Merge + Skip)
		VariantB = "EXP02_B", -- SuperSimple (10s: 4 starters active -> $0 5th -> instant 5->1 Merge)
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-03_EarlyMergeCost",
		ShortKey = "EXP03",
		Layer = "L1_Exclusive",
		Salt = "hotpot_exp03_mergecost_v1",
		VariantA = "EXP03_A", -- Baseline Zone 1A pad curve
		VariantB = "EXP03_B", -- Spec Delta: -20% Faster First 3 Merges
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-07_SupplyConsumption",
		ShortKey = "EXP07",
		Layer = "L1_Exclusive",
		Salt = "hotpot_exp07_supplydemand_v1",
		VariantA = "EXP07_A", -- Flat 1 supply per serving (all rooms)
		VariantB = "EXP07_B", -- Room-scaled supply demand (1 / 10 / 250 / 2.5K / 50K / 500K)
		SplitRatioB = 0.50,
		Active = true,
	},

	-- ==================== LAYER 2: ORTHOGONAL MID/LATE-GAME (1 PER PLAYER) ====================
	{
		Id = "EXP-04_PerkFrequency",
		ShortKey = "EXP04",
		Layer = "L2_Orthogonal",
		Salt = "hotpot_exp04_perks_v1",
		VariantA = "EXP04_A", -- Standard Optional Table Perk Cadence (45s)
		VariantB = "EXP04_B", -- Spec Delta: High Cadence 1.5x (30s)
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-05_OfflineRate",
		ShortKey = "EXP05",
		Layer = "L2_Orthogonal",
		Salt = "hotpot_exp05_offline_v1",
		VariantA = "EXP05_A", -- 30% Live Rate / 4h Cap
		VariantB = "EXP05_B", -- 50% Live Rate / 6h Cap
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-06_ShopPromptTiming",
		ShortKey = "EXP06",
		Layer = "L2_Orthogonal",
		Salt = "hotpot_exp06_shopnudge_v1",
		VariantA = "EXP06_A", -- Passive Shop Button Only
		VariantB = "EXP06_B", -- Spec Delta: Soft Non-Blocking Prompt After Zone 1B Unlock
		SplitRatioB = 0.50,
		Active = true,
	},
}

ExperimentConfig.ById = {} :: { [string]: ExperimentDef }
ExperimentConfig.LayerPools = {
	L1_Exclusive = {} :: { ExperimentDef },
	L2_Orthogonal = {} :: { ExperimentDef },
}
for _, def in ipairs(ExperimentConfig.Definitions) do
	ExperimentConfig.ById[def.Id] = def :: ExperimentDef
	if def.Active then
		table.insert(ExperimentConfig.LayerPools[def.Layer], def :: ExperimentDef)
	end
end

-- Room-scaled supply consumption table for EXP-07 Variant B (Normal stays 1 so Lv 1 Walker never soft-locks!)
ExperimentConfig.SCALED_SUPPLY_COST_BY_ROOM = {
	Normal = 1,
	Booth = 10,
	VIP = 250,
	Banquet = 2500,
	Rooftop = 50000,
	Presidential = 500000,
}

-- Pure Luau FNV-1a 32-bit deterministic hash (zero external dependencies, identical in Studio & Lune tests)
function ExperimentConfig.HashString(input: string): number
	local hash = 2166136261
	for i = 1, #input do
		hash = bit32.bxor(hash, string.byte(input, i))
		local lo = bit32.band(hash, 0xFFFF)
		local hi = bit32.rshift(hash, 16)
		local pLo = lo * 16777619
		local pHi = hi * 16777619
		hash = bit32.band(pLo + bit32.lshift(bit32.band(pHi, 0xFFFF), 16), 0xFFFFFFFF)
	end
	return hash
end

-- Deterministically bucket a UserId for one experiment
function ExperimentConfig.AssignVariant(userId: number, exp: ExperimentDef): string
	if not exp.Active then
		return exp.VariantA
	end
	local key = string.format("%s:%d:%s", exp.Id, math.floor(userId), exp.Salt)
	local h = ExperimentConfig.HashString(key)
	local bucket = (h % 10000) / 10000.0
	return if bucket < exp.SplitRatioB then exp.VariantB else exp.VariantA
end

-- Picks strictly 1 experiment from L1_Exclusive and 1 experiment from L2_Orthogonal per player
function ExperimentConfig.PickLayerExperiments(userId: number): (string?, string?)
	local uid = math.floor(userId)
	local l1Pool = ExperimentConfig.LayerPools.L1_Exclusive
	local l2Pool = ExperimentConfig.LayerPools.L2_Orthogonal

	local l1Id: string? = nil
	if #l1Pool > 0 then
		local idx1 = (ExperimentConfig.HashString(string.format("layer1_router:%d:hotpot_v1", uid)) % #l1Pool) + 1
		l1Id = l1Pool[idx1].Id
	end

	local l2Id: string? = nil
	if #l2Pool > 0 then
		local idx2 = (ExperimentConfig.HashString(string.format("layer2_router:%d:hotpot_v1", uid)) % #l2Pool) + 1
		l2Id = l2Pool[idx2].Id
	end

	return l1Id, l2Id
end

-- Assigns strictly 1 L1 + 1 L2 active experiment per player; all other experiments stay pinned to Control (VariantA).
-- Persists existing assignments cleanly across sessions.
function ExperimentConfig.EnsureAllAssignments(userId: number, existing: { [string]: string }?): { [string]: string }
	local out: { [string]: string } = {}
	if existing then
		for k, v in pairs(existing) do
			out[k] = v
		end
	end

	local pickedL1, pickedL2 = ExperimentConfig.PickLayerExperiments(userId)
	if out["_ActiveL1"] == nil and pickedL1 then
		out["_ActiveL1"] = pickedL1
	end
	if out["_ActiveL2"] == nil and pickedL2 then
		out["_ActiveL2"] = pickedL2
	end

	local activeL1 = out["_ActiveL1"]
	local activeL2 = out["_ActiveL2"]

	for _, exp in ipairs(ExperimentConfig.Definitions) do
		if out[exp.Id] == nil then
			if exp.Id == activeL1 or exp.Id == activeL2 then
				out[exp.Id] = ExperimentConfig.AssignVariant(userId, exp)
			else
				-- Not enrolled in this experiment -> hold cleanly at Control (VariantA)
				out[exp.Id] = exp.VariantA
			end
		end
	end
	return out
end

-- Returns the 1-2 active experiment IDs a player is actually enrolled in (for clean uncontaminated cohort reporting)
function ExperimentConfig.GetEnrolledExperimentIds(experiments: { [string]: string }): { string }
	local ids = {}
	if type(experiments["_ActiveL1"]) == "string" and ExperimentConfig.ById[experiments["_ActiveL1"]] then
		table.insert(ids, experiments["_ActiveL1"])
	end
	if type(experiments["_ActiveL2"]) == "string" and ExperimentConfig.ById[experiments["_ActiveL2"]] then
		table.insert(ids, experiments["_ActiveL2"])
	end
	return ids
end

-- Concrete parameter getters used across server services
function ExperimentConfig.GetPerkIntervalSec(experiments: { [string]: string }): number
	return if experiments["EXP-04_PerkFrequency"] == "EXP04_B" then 30 else 45
end

function ExperimentConfig.GetOfflineParams(experiments: { [string]: string }): (number, number)
	if experiments["EXP-05_OfflineRate"] == "EXP05_B" then
		return 0.50, 6
	end
	return 0.30, 4
end

function ExperimentConfig.GetSupplyCostPerServing(experiments: { [string]: string }, roomType: string): number
	if experiments["EXP-07_SupplyConsumption"] == "EXP07_B" then
		return ExperimentConfig.SCALED_SUPPLY_COST_BY_ROOM[roomType] or 1
	end
	return 1
end

return ExperimentConfig
