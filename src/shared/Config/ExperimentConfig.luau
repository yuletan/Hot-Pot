--!strict
-- Full 6-Experiment A/B Testing Configuration + Deterministic Salted UserId Hash Bucketing
-- Reflects all approved Spec Deltas (EXP-03 -20% first 3 merges, EXP-04 1.5x cadence, EXP-06 Zone 1B prompt).

local ExperimentConfig = {}

export type ExperimentDef = {
	Id: string,
	ShortKey: string,
	Salt: string,
	VariantA: string,
	VariantB: string,
	SplitRatioB: number, -- 0.50 = 50/50 split
	Active: boolean,
}

ExperimentConfig.Definitions = {
	{
		Id = "EXP-01_SupplyPickup",
		ShortKey = "EXP01",
		Salt = "hotpot_exp01_supply_v1",
		VariantA = "EXP01_A", -- Manual Stand-to-Collect before Zone 1B Conveyor
		VariantB = "EXP01_B", -- Slow NPC Hauler (20% speed bit-by-bit) + 5x manual assist
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-02_TutorialMode",
		ShortKey = "EXP02",
		Salt = "hotpot_exp02_tutorial_v1",
		VariantA = "EXP02_A", -- Simple (30s: Starter Pad -> Cashier -> First 5->1 Merge + Skip)
		VariantB = "EXP02_B", -- SuperSimple (10s: 4 starters active -> $0 5th -> instant 5->1 Merge)
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-03_EarlyMergeCost",
		ShortKey = "EXP03",
		Salt = "hotpot_exp03_mergecost_v1",
		VariantA = "EXP03_A", -- Baseline Zone 1A pad curve
		VariantB = "EXP03_B", -- Spec Delta: -20% Faster First 3 Merges
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-04_PerkFrequency",
		ShortKey = "EXP04",
		Salt = "hotpot_exp04_perks_v1",
		VariantA = "EXP04_A", -- Standard Optional Table Perk Cadence (45s)
		VariantB = "EXP04_B", -- Spec Delta: High Cadence 1.5x (30s)
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-05_OfflineRate",
		ShortKey = "EXP05",
		Salt = "hotpot_exp05_offline_v1",
		VariantA = "EXP05_A", -- 30% Live Rate / 4h Cap
		VariantB = "EXP05_B", -- 50% Live Rate / 6h Cap
		SplitRatioB = 0.50,
		Active = true,
	},
	{
		Id = "EXP-06_ShopPromptTiming",
		ShortKey = "EXP06",
		Salt = "hotpot_exp06_shopnudge_v1",
		VariantA = "EXP06_A", -- Passive Shop Button Only
		VariantB = "EXP06_B", -- Spec Delta: Soft Non-Blocking Prompt After Zone 1B Unlock
		SplitRatioB = 0.50,
		Active = true,
	},
}

-- Pure Luau FNV-1a 32-bit deterministic hash (zero external dependencies, identical in Studio & Lune tests)
function ExperimentConfig.HashString(input: string): number
	local hash = 2166136261
	for i = 1, #input do
		hash = bit32.bxor(hash, string.byte(input, i))
		-- FNV prime 16777619 mod 2^32 using 16-bit split to avoid double precision drift
		local lo = bit32.band(hash, 0xFFFF)
		local hi = bit32.rshift(hash, 16)
		local pLo = lo * 16777619
		local pHi = hi * 16777619
		hash = bit32.band(pLo + bit32.lshift(bit32.band(pHi, 0xFFFF), 16), 0xFFFFFFFF)
	end
	return hash
end

-- Deterministically bucket a UserId for one experiment (persisted on first join)
function ExperimentConfig.AssignVariant(userId: number, exp: ExperimentDef): string
	if not exp.Active then
		return exp.VariantA
	end
	local key = string.format("%s:%d:%s", exp.Id, math.floor(userId), exp.Salt)
	local h = ExperimentConfig.HashString(key)
	local bucket = (h % 10000) / 10000.0
	return if bucket < exp.SplitRatioB then exp.VariantB else exp.VariantA
end

-- Assigns all missing experiments for a player while preserving existing persisted assignments
function ExperimentConfig.EnsureAllAssignments(userId: number, existing: { [string]: string }?): { [string]: string }
	local out: { [string]: string } = {}
	if existing then
		for k, v in pairs(existing) do
			out[k] = v
		end
	end
	for _, exp in ipairs(ExperimentConfig.Definitions) do
		if out[exp.Id] == nil then
			out[exp.Id] = ExperimentConfig.AssignVariant(userId, exp)
		end
	end
	return out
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

return ExperimentConfig
