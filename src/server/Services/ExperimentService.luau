--!strict
-- Server-Only A/B Experimentation & Roblox AnalyticsService Bridge (TRAP 6 + M9 Rate-Limit Compliant)
-- Rules Enforced:
--   1. AnalyticsService calls are strictly server-only and wrapped in pcall for Studio safety.
--   2. Exactly 6 unique funnels (strictly <= 10 limit); custom fields passed on Step 1:
--        [1] Onboarding (LogOnboardingFunnelStepEvent, strictly ordered Steps 1..5: Joined -> Plot -> Hall -> Table -> Completed)
--        [2] ZoneProgression (Steps 1..7)
--        [3] MergeProgression (Steps 1..6)
--        [4] PadPurchaseMilestones (Steps 1..10)
--        [5] ActiveGameplay (Steps 1..7: Joined -> DistinctActivities_1..6 — monotonic, never backfills undone actions!)
--        [6] MonetizationShop (Steps 1..4)
--   3. CustomField01..03 ONLY hold compact enum strings (total unique combos ~1,053 << 8,000 cap).
--      NEVER logs UserId, timestamps, or raw cash numbers in CustomFields!
--   4. Per-player step deduplication + 6s coalescing for repeatable spawner & economy bursts (M9 rate-limit safety).

local AnalyticsService = game:GetService("AnalyticsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ExperimentConfig = require(Shared.Config.ExperimentConfig)
local ProfileTypes = require(Shared.Types.ProfileTypes)

type PlayerProfile = ProfileTypes.PlayerProfile

type EconomyBatch = {
	FlowType: Enum.AnalyticsEconomyFlowType,
	Amount: number,
	EndingBalance: number,
	TransactionType: string,
	ItemSku: string?,
}

type PadBatch = {
	PadId: string,
	Zone: string,
	Count: number,
}

local ExperimentService = {}

-- Deduplication cache: loggedSteps[userId]["FunnelName:StepNum"] = true
local loggedSteps: { [number]: { [string]: boolean } } = {}
-- M9 Rate-limit coalescing buffers flushed every 6s (or on leave)
local economyBuffers: { [number]: { [string]: EconomyBatch } } = {}
local spawnerPadBuffers: { [number]: { [string]: PadBatch } } = {}
local lastFlushClock: { [number]: number } = {}
local FLUSH_INTERVAL_SEC = 6.0

local ACTIVE_KINDS = { "cook_special", "soup_pour", "clear_table", "table_perk", "bian_lian", "customer_mode" }

local PAD_MILESTONE_THRESHOLDS = {
	{ Count = 1, Step = 1, Name = "Pads_01_FirstUnlock" },
	{ Count = 3, Step = 2, Name = "Pads_03_KitchenReady" },
	{ Count = 6, Step = 3, Name = "Pads_06_MidZone1A" },
	{ Count = 11, Step = 4, Name = "Pads_11_Zone1AComplete" },
	{ Count = 16, Step = 5, Name = "Pads_16_MidZone1B" },
	{ Count = 22, Step = 6, Name = "Pads_22_Floor1Complete" },
	{ Count = 28, Step = 7, Name = "Pads_28_MidFloor2" },
	{ Count = 34, Step = 8, Name = "Pads_34_Floor2Complete" },
	{ Count = 40, Step = 9, Name = "Pads_40_MidFloor3" },
	{ Count = 46, Step = 10, Name = "Pads_46_AllMaxed" },
}

local function markStepOnce(userId: number, key: string): boolean
	local seen = loggedSteps[userId]
	if not seen then
		seen = {}
		loggedSteps[userId] = seen
	end
	if seen[key] then
		return false
	end
	seen[key] = true
	return true
end

local function getL1Tag(profile: PlayerProfile): string
	local exps = profile.Experiments
	local activeL1 = exps["_ActiveL1"]
	return if activeL1 and exps[activeL1] then exps[activeL1] else "L1_NONE"
end

-- 2-Layer Mutual Exclusion Analytics Breakdown (9 L1 values x 7 L2 values x 1 schema = 63 combinations << 8,000 cap!)
local function buildCompactCustomFields(profile: PlayerProfile): { [string]: string }
	local exps = profile.Experiments
	local activeL2 = exps["_ActiveL2"]
	local l1Tag = getL1Tag(profile)
	local l2Tag = if activeL2 and exps[activeL2] then exps[activeL2] else "L2_NONE"
	return {
		[Enum.AnalyticsCustomFieldKeys.CustomField01.Name] = l1Tag,
		[Enum.AnalyticsCustomFieldKeys.CustomField02.Name] = l2Tag,
		[Enum.AnalyticsCustomFieldKeys.CustomField03.Name] = "L1L2_v1",
	}
end

function ExperimentService.GetVariant(profile: PlayerProfile, experimentId: string): string
	return profile.Experiments[experimentId] or "A"
end

function ExperimentService.IsVariantB(profile: PlayerProfile, experimentId: string): boolean
	local v = profile.Experiments[experimentId]
	return v ~= nil and string.sub(v, -2) == "_B"
end

-- C1 Fix: Onboarding funnel ONLY logs mandatory ordered steps (1 Joined, 2 Plot, 3 Hall, 4 Table, 5 Completed).
function ExperimentService.LogOnboardingStep(player: Player, profile: PlayerProfile, stepNumber: number, stepName: string)
	if not markStepOnce(player.UserId, "Onboarding:" .. tostring(stepNumber)) then
		return
	end
	pcall(function()
		local fields = if stepNumber == 1 then buildCompactCustomFields(profile) else nil
		AnalyticsService:LogOnboardingFunnelStepEvent(player, stepNumber, stepName, fields)
	end)
end

function ExperimentService.LogProgressionFunnel(player: Player, profile: PlayerProfile, funnelName: string, sessionKey: string, stepNumber: number, stepName: string)
	if not markStepOnce(player.UserId, funnelName .. ":" .. tostring(stepNumber)) then
		return
	end
	pcall(function()
		local fields = if stepNumber == 1 then buildCompactCustomFields(profile) else nil
		AnalyticsService:LogFunnelStepEvent(player, funnelName, sessionKey, stepNumber, stepName, fields)
	end)
end

function ExperimentService.LogCustomMetric(player: Player, profile: PlayerProfile, eventName: string, value: number?)
	pcall(function()
		AnalyticsService:LogCustomEvent(player, eventName, value or 1, buildCompactCustomFields(profile))
	end)
end

-- Tracks EVERY individual upgrade/spawner button purchase (9 L1 tags x 62 padIds = 558 combos << 8,000 cap).
-- M9 Fix: Repeatable spawner purchases are coalesced every 6s so standing on a spawner never hits the 120+20*CCU/min limit.
function ExperimentService.LogPadPurchase(player: Player, profile: PlayerProfile, padId: string, zone: string, uniqueUnlockedCount: number, isRepeatable: boolean?)
	if isRepeatable then
		local uid = player.UserId
		local buf = spawnerPadBuffers[uid]
		if not buf then
			buf = {}
			spawnerPadBuffers[uid] = buf
		end
		local existing = buf[padId]
		if existing then
			existing.Count += 1
		else
			buf[padId] = { PadId = padId, Zone = zone, Count = 1 }
		end
	else
		pcall(function()
			AnalyticsService:LogCustomEvent(player, "PadPurchased", 1, {
				[Enum.AnalyticsCustomFieldKeys.CustomField01.Name] = getL1Tag(profile),
				[Enum.AnalyticsCustomFieldKeys.CustomField02.Name] = padId,
				[Enum.AnalyticsCustomFieldKeys.CustomField03.Name] = zone,
			})
		end)
	end

	local sessionKey = tostring(player.UserId)
	for _, milestone in ipairs(PAD_MILESTONE_THRESHOLDS) do
		if uniqueUnlockedCount >= milestone.Count then
			ExperimentService.LogProgressionFunnel(player, profile, "PadPurchaseMilestones", sessionKey, milestone.Step, milestone.Name)
		end
	end
end

-- Tracks EVERY 5->1 automatic merge with exact category/role/tier breakdown (9 L1 tags x 48 tags = 432 combos << 8,000 cap)
function ExperimentService.LogMergeProgression(
	player: Player,
	profile: PlayerProfile,
	category: string,
	role: string?,
	toTier: number,
	cascadeDepth: number?
)
	local tagPrefix = if category == "Supplier" then "Sup" else (role or "Staff")
	local detailTag = string.format("%s_T%d", tagPrefix, math.floor(toTier))
	pcall(function()
		AnalyticsService:LogCustomEvent(player, "AutoMerge_5to1", math.max(1, cascadeDepth or 1), {
			[Enum.AnalyticsCustomFieldKeys.CustomField01.Name] = getL1Tag(profile),
			[Enum.AnalyticsCustomFieldKeys.CustomField02.Name] = detailTag,
			[Enum.AnalyticsCustomFieldKeys.CustomField03.Name] = category,
		})
	end)

	local sessionKey = tostring(player.UserId)
	ExperimentService.LogProgressionFunnel(player, profile, "MergeProgression", sessionKey, 2, "FirstMerge_5to1")
	if category == "Supplier" then
		if toTier >= 3 then
			ExperimentService.LogProgressionFunnel(player, profile, "MergeProgression", sessionKey, 3, "Supplier_Tier3")
		end
		if toTier >= 5 then
			ExperimentService.LogProgressionFunnel(player, profile, "MergeProgression", sessionKey, 4, "Supplier_Tier5")
		end
		if toTier >= 8 then
			ExperimentService.LogProgressionFunnel(player, profile, "MergeProgression", sessionKey, 5, "Supplier_Tier8_Canal")
		end
		if toTier >= 11 then
			ExperimentService.LogProgressionFunnel(player, profile, "MergeProgression", sessionKey, 6, "Supplier_Tier11_Air")
		end
		if toTier >= 13 then
			ExperimentService.LogCustomMetric(player, profile, "Supplier_Tier13_Cosmic", 1)
		end
	end
end

-- C1 Fix (Patch P2): ActiveGameplay funnel counts DISTINCT active gameplay types tried (1..6),
-- so Roblox never auto-completes independent activities the player never performed!
function ExperimentService.LogActiveGameplayProgress(player: Player, profile: PlayerProfile)
	local counts = profile.ActivityCounts or {}
	local distinct = 0
	for _, kind in ipairs(ACTIVE_KINDS) do
		if (counts[kind] or 0) > 0 then
			distinct += 1
		end
	end
	local sessionKey = tostring(player.UserId)
	for i = 1, distinct do
		ExperimentService.LogProgressionFunnel(player, profile, "ActiveGameplay", sessionKey, i + 1, "DistinctActivities_" .. tostring(i))
	end
end

function ExperimentService.LogMonetizationStep(player: Player, profile: PlayerProfile, stepNumber: number, stepName: string)
	ExperimentService.LogProgressionFunnel(player, profile, "MonetizationShop", tostring(player.UserId), stepNumber, stepName)
end

-- M9 Fix: Coalesce rapid economy transactions per (FlowType, TransactionType) every 6s to stay well below rate limits
function ExperimentService.LogCashEconomy(
	player: Player,
	profile: PlayerProfile,
	flowType: Enum.AnalyticsEconomyFlowType,
	amount: number,
	endingBalance: number,
	transactionType: string,
	itemSku: string?
)
	local uid = player.UserId
	local buf = economyBuffers[uid]
	if not buf then
		buf = {}
		economyBuffers[uid] = buf
	end
	local key = tostring(flowType) .. ":" .. transactionType
	local existing = buf[key]
	if existing then
		existing.Amount += math.max(1, math.floor(amount))
		existing.EndingBalance = math.max(0, math.floor(endingBalance))
		existing.ItemSku = itemSku or existing.ItemSku
	else
		buf[key] = {
			FlowType = flowType,
			Amount = math.max(1, math.floor(amount)),
			EndingBalance = math.max(0, math.floor(endingBalance)),
			TransactionType = transactionType,
			ItemSku = itemSku,
		}
	end
end

function ExperimentService.FlushPlayer(player: Player, profile: PlayerProfile?, force: boolean?)
	local uid = player.UserId
	local now = os.clock()
	if not force and (now - (lastFlushClock[uid] or 0)) < FLUSH_INTERVAL_SEC then
		return
	end
	lastFlushClock[uid] = now
	if not profile then
		return
	end

	local ecoBuf = economyBuffers[uid]
	if ecoBuf then
		economyBuffers[uid] = nil
		local fields = buildCompactCustomFields(profile)
		for _, batch in pairs(ecoBuf) do
			pcall(function()
				AnalyticsService:LogEconomyEvent(
					player,
					batch.FlowType,
					"Cash",
					math.max(1, math.floor(batch.Amount)),
					math.max(0, math.floor(batch.EndingBalance)),
					batch.TransactionType,
					batch.ItemSku,
					fields
				)
			end)
		end
	end

	local padBuf = spawnerPadBuffers[uid]
	if padBuf then
		spawnerPadBuffers[uid] = nil
		local l1Tag = getL1Tag(profile)
		for _, batch in pairs(padBuf) do
			pcall(function()
				AnalyticsService:LogCustomEvent(player, "PadPurchased", math.max(1, batch.Count), {
					[Enum.AnalyticsCustomFieldKeys.CustomField01.Name] = l1Tag,
					[Enum.AnalyticsCustomFieldKeys.CustomField02.Name] = batch.PadId,
					[Enum.AnalyticsCustomFieldKeys.CustomField03.Name] = batch.Zone,
				})
			end)
		end
	end
end

function ExperimentService.InitPlayer(player: Player, profile: PlayerProfile)
	loggedSteps[player.UserId] = {}
	economyBuffers[player.UserId] = {}
	spawnerPadBuffers[player.UserId] = {}
	lastFlushClock[player.UserId] = os.clock()
	profile.Experiments = ExperimentConfig.EnsureAllAssignments(player.UserId, profile.Experiments)

	local sessionKey = tostring(player.UserId)
	-- Step 1 of every funnel attaches the 2-layer A/B cohort CustomFields (TRAP 6 compliant)
	ExperimentService.LogOnboardingStep(player, profile, 1, "JoinedAndBucketed")
	ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", sessionKey, 1, "Zone1A_Started")
	ExperimentService.LogProgressionFunnel(player, profile, "MergeProgression", sessionKey, 1, "MergeFunnel_Joined")
	ExperimentService.LogProgressionFunnel(player, profile, "ActiveGameplay", sessionKey, 1, "Active_Joined")
	ExperimentService.LogProgressionFunnel(player, profile, "MonetizationShop", sessionKey, 1, "Shop_Eligible")
end

function ExperimentService.CleanupPlayer(userId: number)
	loggedSteps[userId] = nil
	economyBuffers[userId] = nil
	spawnerPadBuffers[userId] = nil
	lastFlushClock[userId] = nil
end

return ExperimentService
