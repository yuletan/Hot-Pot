--!strict
-- Daily Playtime Rewards Ladder (8 escalating milestones: Coins, Speed Boost, 2x Customers 5m, & AFK Time-Skip!)
-- Resets cleanly each UTC day; Cash/TimeSkip rewards scale live with player's restaurant RollingCashPerMin.

local PlaytimeRewardConfig = {}

export type RewardKind = "Coins" | "SpeedBoost" | "DoubleCustomers" | "TimeSkip"

export type PlaytimeRewardSpec = {
	Id: string,
	Order: number,
	RequiredSec: number,
	Kind: RewardKind,
	Title: string,
	Description: string,
	DurationSec: number?,   -- For DoubleCustomers / SpeedBoost
	SpeedMult: number?,     -- For SpeedBoost (e.g. 1.35 or 1.50)
	IncomeMinutes: number?, -- For Coins / TimeSkip (multiplied by RollingCashPerMin)
	MinCash: number?,       -- Minimum cash floor so brand-new plots still get an exciting reward
}

PlaytimeRewardConfig.Rewards = {
	{
		Id = "pt_01_coins_5m",
		Order = 1,
		RequiredSec = 5 * 60,
		Kind = "Coins",
		Title = "Starter Coin Pouch",
		Description = "Instant cash burst (3m live earnings)",
		IncomeMinutes = 3,
		MinCash = 250,
	},
	{
		Id = "pt_02_speed_10m",
		Order = 2,
		RequiredSec = 10 * 60,
		Kind = "SpeedBoost",
		Title = "Swift Service (+35%)",
		Description = "+35% Walk & Table Service Speed for 5 min",
		DurationSec = 5 * 60,
		SpeedMult = 1.35,
	},
	{
		Id = "pt_03_2x_cust_20m",
		Order = 3,
		RequiredSec = 20 * 60,
		Kind = "DoubleCustomers",
		Title = "2x Customers (5 min)",
		Description = "2x dining rush & table turnover for 5 min",
		DurationSec = 5 * 60,
	},
	{
		Id = "pt_04_timeskip_35m",
		Order = 4,
		RequiredSec = 35 * 60,
		Kind = "TimeSkip",
		Title = "15m AFK Time-Skip",
		Description = "Instantly claim 15 min of AFK restaurant earnings",
		IncomeMinutes = 15,
		MinCash = 1500,
	},
	{
		Id = "pt_05_coins_50m",
		Order = 5,
		RequiredSec = 50 * 60,
		Kind = "Coins",
		Title = "Imperial Coin Chest",
		Description = "Big instant cash payout (8m live earnings)",
		IncomeMinutes = 8,
		MinCash = 4000,
	},
	{
		Id = "pt_06_2x_cust_70m",
		Order = 6,
		RequiredSec = 70 * 60,
		Kind = "DoubleCustomers",
		Title = "2x Customers Rush (5m)",
		Description = "2x dining rush & table turnover for 5 min",
		DurationSec = 5 * 60,
	},
	{
		Id = "pt_07_speed_90m",
		Order = 7,
		RequiredSec = 90 * 60,
		Kind = "SpeedBoost",
		Title = "Turbo Kitchen (+50%)",
		Description = "+50% Walk & Table Service Speed for 5 min",
		DurationSec = 5 * 60,
		SpeedMult = 1.50,
	},
	{
		Id = "pt_08_timeskip_120m",
		Order = 8,
		RequiredSec = 120 * 60,
		Kind = "TimeSkip",
		Title = "30m Grand Time-Skip",
		Description = "Instantly claim 30 min of AFK restaurant earnings",
		IncomeMinutes = 30,
		MinCash = 12000,
	},
}

PlaytimeRewardConfig.ById = {} :: { [string]: PlaytimeRewardSpec }
for _, spec in ipairs(PlaytimeRewardConfig.Rewards) do
	PlaytimeRewardConfig.ById[spec.Id] = spec :: PlaytimeRewardSpec
end

-- Computes exact cash payout for Coins / TimeSkip rewards scaled to restaurant live $/min
function PlaytimeRewardConfig.ComputeCashAmount(spec: PlaytimeRewardSpec, rollingCashPerMin: number): number
	local mins = spec.IncomeMinutes or 0
	local floorCash = spec.MinCash or 0
	local liveAmt = math.floor(math.max(0, rollingCashPerMin) * mins + 0.5)
	return math.max(floorCash, liveAmt)
end

-- Counts how many playtime rewards are unlocked and unclaimed right now
function PlaytimeRewardConfig.GetClaimableCount(playtimeSec: number, claimedMap: { [string]: boolean }?): number
	local claimed = claimedMap or {}
	local count = 0
	for _, spec in ipairs(PlaytimeRewardConfig.Rewards) do
		if playtimeSec >= spec.RequiredSec and not claimed[spec.Id] then
			count += 1
		end
	end
	return count
end

-- Returns seconds remaining until next locked reward (or nil if all 8 reached)
function PlaytimeRewardConfig.GetNextUnlockRemainingSec(playtimeSec: number, claimedMap: { [string]: boolean }?): number?
	local claimed = claimedMap or {}
	for _, spec in ipairs(PlaytimeRewardConfig.Rewards) do
		if not claimed[spec.Id] then
			if playtimeSec >= spec.RequiredSec then
				return 0
			end
			return math.ceil(spec.RequiredSec - playtimeSec)
		end
	end
	return nil
end

function PlaytimeRewardConfig.FormatCountdown(seconds: number): string
	local s = math.max(0, math.floor(seconds))
	local m = math.floor(s / 60)
	local rem = s % 60
	return string.format("%02d:%02d", m, rem)
end

return PlaytimeRewardConfig
