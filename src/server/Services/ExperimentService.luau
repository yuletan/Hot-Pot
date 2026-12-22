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

-- High #5 Fix: Roblox AnalyticsService requires string keys via Enum.AnalyticsCustomFieldKeys.CustomField01..03.Name
local function buildCompactCustomFields(profile: PlayerProfile): { [string]: string }
	return {
		[Enum.AnalyticsCustomFieldKeys.CustomField01.Name] = profile.Experiments["EXP-01_SupplyPickup"] or "EXP01_A",
		[Enum.AnalyticsCustomFieldKeys.CustomField02.Name] = profile.Experiments["EXP-02_TutorialMode"] or "EXP02_A",
		[Enum.AnalyticsCustomFieldKeys.CustomField03.Name] = profile.Experiments["EXP-03_EarlyMergeCost"] or "EXP03_A",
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
