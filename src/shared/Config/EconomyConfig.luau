--!strict
-- Core Economy, Payout Formula, 5-Star Mastery & Offline Cash Bank Configuration (Cash-Only $)

local EconomyConfig = {}

-- Cash-Only Economy: No Gems, No Rebirth in v1.0
EconomyConfig.STARTING_CASH = 75
EconomyConfig.STARTING_SUPPLIES = 25
EconomyConfig.SUPPLY_COST_PER_SERVING = 1

-- Room Multipliers (GDD §2 — Locked)
EconomyConfig.RoomMultipliers = {
	Normal = 1.0,
	Booth = 1.5,
	VIP = 4.0,
	Banquet = 12.0,
	Rooftop = 25.0,
	Presidential = 60.0,
}

-- 5-Star Food Mastery Thresholds & Multipliers (GDD §4 — Locked)
EconomyConfig.MasteryTiers = {
	{ Stars = 1, Servings = 25, Bonus = 0.15 },
	{ Stars = 2, Servings = 150, Bonus = 0.35 },
	{ Stars = 3, Servings = 750, Bonus = 0.75 },
	{ Stars = 4, Servings = 3000, Bonus = 1.50 },
	{ Stars = 5, Servings = 10000, Bonus = 3.00 }, -- + Golden Platter Aura
}

-- Offline Cash Bank Baseline Constants (GDD §2 + EXP-05 override support)
EconomyConfig.OFFLINE_RATE_MULTIPLIER = 0.30
EconomyConfig.OFFLINE_MAX_HOURS = 4
EconomyConfig.OFFLINE_VIP_BONUS_HOURS = 4
EconomyConfig.OFFLINE_HARD_CAP_HOURS = 12
EconomyConfig.OFFLINE_MIN_AWAY_SECONDS = 120

-- Active Buff Constants
EconomyConfig.BIAN_LIAN_COOLDOWN_SEC = 90
EconomyConfig.BIAN_LIAN_DURATION_SEC = 25
EconomyConfig.BIAN_LIAN_TIP_MULT = 1.50 -- +50% room-wide tips
EconomyConfig.BIAN_LIAN_HYPE_BONUS = 2.00 -- +200% Hype
EconomyConfig.BIRTHDAY_SWARM_MULT = 1.50

-- Customer Level Multiplier: 1 + (CustomerLv - 1) * 0.15
function EconomyConfig.GetCustomerLevelMultiplier(customerLv: number): number
	local clamped = math.max(1, math.floor(customerLv))
	return 1.0 + (clamped - 1) * 0.15
end

-- Returns (stars: 0..5, multiplier: 1.0..4.0, nextThreshold: number?)
function EconomyConfig.GetMasteryState(servingsCount: number): (number, number, number?)
	local stars = 0
	local bonus = 0.0
	local nextThreshold: number? = EconomyConfig.MasteryTiers[1].Servings
	for i, tier in ipairs(EconomyConfig.MasteryTiers) do
		if servingsCount >= tier.Servings then
			stars = tier.Stars
			bonus = tier.Bonus
			local nxt = EconomyConfig.MasteryTiers[i + 1]
			nextThreshold = if nxt then nxt.Servings else nil
		else
			break
		end
	end
	return stars, 1.0 + bonus, nextThreshold
end

-- Multiplicative Payout Formula (GDD §2 — Locked):
-- TablePayout = BaseDishValue * MasteryMult * PotRarityMult * SupplierTierMult * RoomMult * CustomerLvMult * ActiveBuffs
export type PayoutParams = {
	BaseDishValue: number,
	MasteryMult: number,
	PotRarityMult: number,
	SupplierTierMult: number,
	RoomType: string,
	CustomerLv: number,
	ActiveBuffs: number?,
}

function EconomyConfig.ComputeTablePayout(params: PayoutParams): number
	local roomMult = EconomyConfig.RoomMultipliers[params.RoomType] or 1.0
	local custMult = EconomyConfig.GetCustomerLevelMultiplier(params.CustomerLv)
	local buffs = params.ActiveBuffs or 1.0
	local raw = params.BaseDishValue
		* params.MasteryMult
		* params.PotRarityMult
		* params.SupplierTierMult
		* roomMult
		* custMult
		* buffs
	return math.max(1, math.floor(raw + 0.5))
end

-- Offline Cash Bank Calculation (respecting EXP-05 variants & VIP +4h bonus)
function EconomyConfig.ComputeOfflineEarnings(
	awaySeconds: number,
	rollingCashPerMin: number,
	rateMultiplier: number?,
	baseCapHours: number?,
	hasVIP: boolean?
): number
	if awaySeconds < EconomyConfig.OFFLINE_MIN_AWAY_SECONDS then
		return 0
	end
	local rate = rateMultiplier or EconomyConfig.OFFLINE_RATE_MULTIPLIER
	local maxHours = (baseCapHours or EconomyConfig.OFFLINE_MAX_HOURS)
		+ (if hasVIP then EconomyConfig.OFFLINE_VIP_BONUS_HOURS else 0)
	maxHours = math.min(maxHours, EconomyConfig.OFFLINE_HARD_CAP_HOURS)
	local effectiveSeconds = math.min(awaySeconds, maxHours * 3600)
	local effectiveMinutes = effectiveSeconds / 60
	return math.floor(math.max(0, rollingCashPerMin) * effectiveMinutes * rate + 0.5)
end

-- Compact Suffix Formatter (10, 1K, 10M, 1B, 10T, 1Qa)
local SUFFIXES = { "", "K", "M", "B", "T", "Qa", "Qi" }
function EconomyConfig.FormatNumber(n: number): string
	local absN = math.abs(n)
	if absN < 1000 then
		return tostring(math.floor(n + 0.5))
	end
	local tier = math.floor(math.log10(absN) / 3)
	tier = math.min(tier, #SUFFIXES - 1)
	local scaled = n / (10 ^ (tier * 3))
	if scaled >= 100 then
		return string.format("%.0f%s", scaled, SUFFIXES[tier + 1])
	elseif scaled >= 10 then
		return string.format("%.1f%s", scaled, SUFFIXES[tier + 1]):gsub("%.0([A-Za-z]+)$", "%1")
	else
		return string.format("%.2f%s", scaled, SUFFIXES[tier + 1]):gsub("0+([A-Za-z]+)$", "%1"):gsub("%.([A-Za-z]+)$", "%1")
	end
end

function EconomyConfig.FormatCash(n: number): string
	return "$" .. EconomyConfig.FormatNumber(n)
end

---------------------------------------------------------------------------
-- Star Rating loop (3.0★ -> 5.0★)
---------------------------------------------------------------------------
EconomyConfig.STAR_PAYOUT_MAX_BONUS = 0.25 -- 1.25x at 5.0★
EconomyConfig.STAR_PAYOUT_FLOOR = 0.95 -- below 3.0★
EconomyConfig.STAR_VIP_MAX_CHANCE = 0.15

local function starProgress(starRating: number): number
	return math.clamp((starRating - 3.0) / 2.0, 0, 1)
end

function EconomyConfig.GetStarRatingMultiplier(starRating: number): number
	if starRating ~= starRating then
		return 1.0
	end
	if starRating < 3.0 then
		return EconomyConfig.STAR_PAYOUT_FLOOR
	end
	return 1.0 + starProgress(starRating) * EconomyConfig.STAR_PAYOUT_MAX_BONUS
end

function EconomyConfig.GetStarVIPBonusChance(starRating: number): number
	if starRating ~= starRating then
		return 0
	end
	return starProgress(starRating) * EconomyConfig.STAR_VIP_MAX_CHANCE
end

---------------------------------------------------------------------------
-- Optional player activities (all bonus income; AFK baseline never depends on these)
---------------------------------------------------------------------------
EconomyConfig.COOK_COOLDOWN_SEC = 25 -- Balanced active burst (~2.4x/min max) so pacing stays intact
EconomyConfig.COOK_PERFECT_ACCURACY = 0.95
EconomyConfig.COOK_STAR_XP = 8
EconomyConfig.COOK_STAR_XP_PERFECT = 15
EconomyConfig.CHEF_SPECIAL_BONUS = 0.35
EconomyConfig.SOUP_AUTO_POUR_SEC = 3.0
EconomyConfig.SOUP_POUR_BONUS = 0.25
EconomyConfig.SOUP_STAR_XP = 8
EconomyConfig.CLEAR_STAR_XP = 5
EconomyConfig.NOODLE_STAR_XP = 12

-- Shared by server validation and the client prompt. The starter hall counts as the "starter plot".
function EconomyConfig.CanCookSpecial(unlockedPads: { [string]: boolean }): boolean
	return unlockedPads["z1a_kitchen_pass"] == true or unlockedPads["z1a_starter_hall"] == true
end

function EconomyConfig.ComputeCookTip(rollingCashPerMin: number, accuracy: number): number
	local clamped = math.clamp(accuracy, 0, 1)
	-- Tight accuracy spread (0.75..1.10) gives ~20-26% active boost over AFK without rewarding script-spoofing
	return math.max(20, math.floor(math.max(30, rollingCashPerMin * 0.10) * (0.75 + 0.35 * clamped)))
end

function EconomyConfig.ComputeTidyTip(rollingCashPerMin: number): number
	return math.max(15, math.floor(rollingCashPerMin * 0.06))
end

return EconomyConfig
