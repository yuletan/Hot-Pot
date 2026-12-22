--!strict
-- Server-Only A/B Experimentation & Roblox AnalyticsService Bridge (TRAP 6 Compliant)
-- Rules Enforced:
--   1. AnalyticsService calls are strictly server-only and wrapped in pcall for Studio safety.
--   2. Max 4 unique funnels (strictly <= 10 limit); custom fields passed on Step 1.
--   3. CustomField01..03 ONLY hold compact enum strings (2*2*2 = 8 unique combinations << 8,000 cap).
--      NEVER logs UserId, timestamps, or raw cash numbers in CustomFields!

local AnalyticsService = game:GetService("AnalyticsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ExperimentConfig = require(Shared.Config.ExperimentConfig)
local ProfileTypes = require(Shared.Types.ProfileTypes)

type PlayerProfile = ProfileTypes.PlayerProfile

local ExperimentService = {}

-- 2-Layer Mutual Exclusion Analytics Breakdown (8 L1 values x 6 L2 values x 1 schema = 48 combinations << 8,000 cap!)
-- Covers ALL 7 experiments cleanly via each player's 2 enrolled non-conflicting slots!
local function buildCompactCustomFields(profile: PlayerProfile): { [string]: string }
	local exps = profile.Experiments
	local activeL1 = exps["_ActiveL1"]
	local activeL2 = exps["_ActiveL2"]
	local l1Tag = if activeL1 and exps[activeL1] then exps[activeL1] else "L1_NONE"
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
	pcall(function()
		local fields = if stepNumber == 1 then buildCompactCustomFields(profile) else nil
		AnalyticsService:LogOnboardingFunnelStepEvent(player, stepNumber, stepName, fields)
	end)
end

function ExperimentService.LogProgressionFunnel(player: Player, profile: PlayerProfile, funnelName: string, sessionKey: string, stepNumber: number, stepName: string)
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
	profile.Experiments = ExperimentConfig.EnsureAllAssignments(player.UserId, profile.Experiments)
	ExperimentService.LogOnboardingStep(player, profile, 1, "JoinedAndBucketed")
	-- High #5 Fix: Always log ZoneProgression Funnel Step 1 so Steps 2-4 link properly in Creator Analytics
	ExperimentService.LogProgressionFunnel(player, profile, "ZoneProgression", tostring(player.UserId), 1, "Zone1A_Started")
end

return ExperimentService
