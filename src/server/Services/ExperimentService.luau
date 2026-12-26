--!strict
-- Server-Only A/B Experimentation & Roblox AnalyticsService Bridge (TRAP 6 Compliant)
-- Rules Enforced:
--   1. AnalyticsService calls are strictly server-only and wrapped in pcall for Studio safety.
--   2. Exactly 6 unique funnels (strictly <= 10 limit); custom fields passed on Step 1:
--        [1] Onboarding (LogOnboardingFunnelStepEvent, Steps 1..8)
--        [2] ZoneProgression (Steps 1..7)
--        [3] MergeProgression (Steps 1..6)
--        [4] PadPurchaseMilestones (Steps 1..10)
--        [5] ActiveGameplay (Steps 1..6)
--        [6] MonetizationShop (Steps 1..4)
--   3. CustomField01..03 ONLY hold compact enum strings (total unique combos ~1,053 << 8,000 cap).
--      NEVER logs UserId, timestamps, or raw cash numbers in CustomFields!
--   4. Per-player step deduplication prevents double-firing funnel steps within a session.

local AnalyticsService = game:GetService("AnalyticsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ExperimentConfig = require(Shared.Config.ExperimentConfig)
local ProfileTypes = require(Shared.Types.ProfileTypes)

type PlayerProfile = ProfileTypes.PlayerProfile

local ExperimentService = {}

-- Deduplication cache: loggedSteps[userId]["FunnelName:StepNum"] = true
local loggedSteps: { [number]: { [string]: boolean } } = {}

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
-- Covers ALL 7 experiments cleanly via each player's 2 enrolled non-conflicting slots!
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

-- Tracks EVERY individual upgrade/spawner button purchase (9 L1 tags x 62 padIds = 558 combos << 8,000 cap)
-- Plus fires PadPurchaseMilestones funnel Steps 1..10 as unique unlocks grow.
function ExperimentService.LogPadPurchase(player: Player, profile: PlayerProfile, padId: string, zone: string, uniqueUnlockedCount: number)
	pcall(function()
		AnalyticsService:LogCustomEvent(player, "PadPurchased", 1, {
			[Enum.AnalyticsCustomFieldKeys.CustomField01.Name] = getL1Tag(profile),
			[Enum.AnalyticsCustomFieldKeys.CustomField02.Name] = padId,
			[Enum.AnalyticsCustomFieldKeys.CustomField03.Name] = zone,
		})
	end)

	local sessionKey = tostring(player.UserId)
	for _, milestone in ipairs(PAD_MILESTONE_THRESHOLDS) do
		if uniqueUnlockedCount >= milestone.Count then
			ExperimentService.LogProgressionFunnel(player, profile, "PadPurchaseMilestones", sessionKey, milestone.Step, milestone.Name)
		end
	end
end

-- Tracks EVERY 5->1 automatic merge with exact category/role/tier breakdown (9 L1 tags x 48 tags = 432 combos << 8,000 cap)
-- Plus advances MergeProgression funnel Steps 2..6.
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

function ExperimentService.LogActiveGameplayStep(player: Player, profile: PlayerProfile, stepNumber: number, stepName: string)
	ExperimentService.LogProgressionFunnel(player, profile, "ActiveGameplay", tostring(player.UserId), stepNumber, stepName)
end

function ExperimentService.LogMonetizationStep(player: Player, profile: PlayerProfile, stepNumber: number, stepName: string)
	ExperimentService.LogProgressionFunnel(player, profile, "MonetizationShop", tostring(player.UserId), stepNumber, stepName)
end

function ExperimentService.LogCashEconomy(
	player: Player,
	profile: PlayerProfile,
	flowType: Enum.AnalyticsEconomyFlowType,
	amount: number,
	endingBalance: number,
	transactionType: string,
	itemSku: string?
)
	pcall(function()
		AnalyticsService:LogEconomyEvent(
			player,
			flowType,
			"Cash",
			math.max(1, math.floor(amount)),
			math.max(0, math.floor(endingBalance)),
			transactionType,
			itemSku,
			buildCompactCustomFields(profile)
		)
	end)
end

function ExperimentService.InitPlayer(player: Player, profile: PlayerProfile)
	loggedSteps[player.UserId] = {}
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
end

return ExperimentService
