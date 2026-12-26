--!strict
-- Server-Authoritative Daily Playtime Rewards Service (TRAP 5 Compliant)
-- * Accrues PlaytimeTodaySec strictly on the server (UTC daily reset)
-- * Validates RequestClaimPlaytimeReward against RequiredSec, claimed map, and debounce
-- * Grants Coins, AFK Time-Skip (RollingCashPerMin * minutes), 2x Customers (5 min), and Walk+Service Speed Boost (5 min)

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local PlaytimeRewardConfig = require(Shared.Config.PlaytimeRewardConfig)
local Remotes = require(Shared.Net.Remotes)

local DataService = require(script.Parent.DataService)
local ExperimentService = require(script.Parent.ExperimentService)
local TelemetryAggregator = require(script.Parent.TelemetryAggregator)
local MonetizationService = require(script.Parent.MonetizationService)

local PlaytimeRewardService = {}

local lastClaimByUser: { [number]: number } = {}
local syncAccumByUser: { [number]: number } = {}
local lastBuffStateByUser: { [number]: boolean } = {}

local function ensureTodayReset(profile: any)
	local todayKey = os.date("!%Y-%m-%d")
	if profile.PlaytimeDayKey ~= todayKey then
		profile.PlaytimeDayKey = todayKey
		profile.PlaytimeTodaySec = 0
		profile.ClaimedPlaytimeRewards = {}
	end
end

-- Returns (doubleCustomerMult, serviceSpeedMult) for DiningService table turnover
function PlaytimeRewardService.GetActiveDiningMultipliers(profile: any): (number, number)
	local nowUnix = os.time()
	local buffs = profile and profile.ActiveTempBuffs
	if type(buffs) ~= "table" then
		return 1.0, 1.0
	end
	local custMult = if type(buffs.DoubleCustomersUntil) == "number" and buffs.DoubleCustomersUntil > nowUnix then 2.0 else 1.0
	local speedMult = if type(buffs.SpeedBoostUntil) == "number" and buffs.SpeedBoostUntil > nowUnix
		then (buffs.SpeedBoostMult or 1.35)
		else 1.0
	return custMult, speedMult
end

function PlaytimeRewardService.HandleClaim(player: Player, rewardId: any): boolean
	if type(rewardId) ~= "string" then
		return false
	end
	local now = os.clock()
	if (now - (lastClaimByUser[player.UserId] or 0)) < 0.40 then
		return false
	end
	local profile = DataService.GetProfile(player.UserId)
	local spec = PlaytimeRewardConfig.ById[rewardId]
	if not profile or not spec then
		return false
	end

	ensureTodayReset(profile)
	profile.ClaimedPlaytimeRewards = profile.ClaimedPlaytimeRewards or {}
	if profile.ClaimedPlaytimeRewards[rewardId] then
		return false
	end
	if (profile.PlaytimeTodaySec or 0) < spec.RequiredSec then
		return false
	end

	lastClaimByUser[player.UserId] = now
	profile.ClaimedPlaytimeRewards[rewardId] = true
	profile.ActiveTempBuffs = profile.ActiveTempBuffs or {}
	local nowUnix = os.time()

	if spec.Kind == "Coins" or spec.Kind == "TimeSkip" then
		local amt = PlaytimeRewardConfig.ComputeCashAmount(spec, profile.RollingCashPerMin or 60)
		profile.Cash += amt
		profile.LifetimeCashEarned = (profile.LifetimeCashEarned or 0) + amt
		ExperimentService.LogCashEconomy(player, profile, Enum.AnalyticsEconomyFlowType.Source, amt, profile.Cash, "PlaytimeReward", spec.Id)
	elseif spec.Kind == "DoubleCustomers" then
		local dur = spec.DurationSec or 300
		local baseUntil = math.max(nowUnix, profile.ActiveTempBuffs.DoubleCustomersUntil or 0)
		profile.ActiveTempBuffs.DoubleCustomersUntil = baseUntil + dur
	elseif spec.Kind == "SpeedBoost" then
		local dur = spec.DurationSec or 300
		local baseUntil = math.max(nowUnix, profile.ActiveTempBuffs.SpeedBoostUntil or 0)
		profile.ActiveTempBuffs.SpeedBoostUntil = baseUntil + dur
		profile.ActiveTempBuffs.SpeedBoostMult = math.max(profile.ActiveTempBuffs.SpeedBoostMult or 1.0, spec.SpeedMult or 1.35)
		MonetizationService.ApplyCharacterPerks(player)
	end

	profile.ActivityCounts = profile.ActivityCounts or {}
	profile.ActivityCounts["playtime_reward"] = (profile.ActivityCounts["playtime_reward"] or 0) + 1
	ExperimentService.LogCustomMetric(player, profile, "PlaytimeRewardClaimed", spec.Order)
	if type(TelemetryAggregator.RecordActivity) == "function" then
		TelemetryAggregator.RecordActivity(player.UserId, "playtime_reward")
	end
	DataService.SyncProfile(player)
	return true
end

function PlaytimeRewardService.TickPlayer(player: Player, dt: number)
	local profile = DataService.GetProfile(player.UserId)
	if not profile then
		return
	end
	ensureTodayReset(profile)
	profile.PlaytimeTodaySec = (profile.PlaytimeTodaySec or 0) + dt
	profile.TotalPlaytimeSec = (profile.TotalPlaytimeSec or 0) + dt

	-- Re-apply character WalkSpeed automatically when a SpeedBoost expires
	local nowUnix = os.time()
	local buffs = profile.ActiveTempBuffs
	local speedActive = type(buffs) == "table" and type(buffs.SpeedBoostUntil) == "number" and buffs.SpeedBoostUntil > nowUnix
	if lastBuffStateByUser[player.UserId] ~= speedActive then
		lastBuffStateByUser[player.UserId] = speedActive
		MonetizationService.ApplyCharacterPerks(player)
	end

	-- Lightweight periodic sync every 5s so client countdown/badge stays accurate
	syncAccumByUser[player.UserId] = (syncAccumByUser[player.UserId] or 0) + dt
	if syncAccumByUser[player.UserId] >= 5.0 then
		syncAccumByUser[player.UserId] = 0
		DataService.SyncProfile(player)
	end
end

function PlaytimeRewardService.Init()
	Remotes.GetEvent(Remotes.Events.RequestClaimPlaytimeReward).OnServerEvent:Connect(function(player: Player, rewardId: any)
		PlaytimeRewardService.HandleClaim(player, rewardId)
	end)
end

function PlaytimeRewardService.CleanupPlayer(userId: number)
	lastClaimByUser[userId] = nil
	syncAccumByUser[userId] = nil
	lastBuffStateByUser[userId] = nil
end

return PlaytimeRewardService
