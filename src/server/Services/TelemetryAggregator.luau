--!strict
-- AI-Ready Telemetry Aggregator (GDD §8B Standardized JSON Cohort Export)
-- Tracks 5m/15m/30m retention milestones, median session duration, merges/min, supply idle downtime %,
-- tutorial completion %, gamepass conversion %, and ARPDAU per experiment cohort.

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ExperimentConfig = require(Shared.Config.ExperimentConfig)
local ProfileTypes = require(Shared.Types.ProfileTypes)

type PlayerProfile = ProfileTypes.PlayerProfile

export type SessionMetrics = {
	UserId: number,
	JoinTime: number,
	Experiments: { [string]: string },
	MergesCount: number,
	SupplierHiresCount: number,
	HighestSupplierTier: number,
	ReachedFirstMerge: boolean,
	UnlockedConveyor: boolean,
	TutorialCompleted: boolean,
	KitchenStallSec: number,
	RobuxSpent: number,
	Reached5m: boolean,
	Reached15m: boolean,
	Reached30m: boolean,
}

export type CohortBucket = {
	players: number,
	sessionDurationsMin: { number },
	totalMergesPerMin: number,
	totalSupplierHires: number,
	totalHighestSupplierTier: number,
	reached5mCount: number,
	reached15mCount: number,
	reached30mCount: number,
	reachedFirstMergeCount: number,
	unlockedConveyorCount: number,
	tutorialCompletedCount: number,
	totalStallSec: number,
	totalSessionSec: number,
	purchasersCount: number,
	totalRobux: number,
}

local TelemetryAggregator = {}

local activeSessions: { [number]: SessionMetrics } = {}
local cohortsByExp: { [string]: { [string]: CohortBucket } } = {}
local webhookUrl: string? = nil

local function getOrCreateBucket(expId: string, variant: string): CohortBucket
	if not cohortsByExp[expId] then
		cohortsByExp[expId] = {}
	end
	local bucket = cohortsByExp[expId][variant]
	if not bucket then
		bucket = {
			players = 0,
			sessionDurationsMin = {},
			totalMergesPerMin = 0,
			totalSupplierHires = 0,
			totalHighestSupplierTier = 0,
			reached5mCount = 0,
			reached15mCount = 0,
			reached30mCount = 0,
			reachedFirstMergeCount = 0,
			unlockedConveyorCount = 0,
			tutorialCompletedCount = 0,
			totalStallSec = 0,
			totalSessionSec = 0,
			purchasersCount = 0,
			totalRobux = 0,
		}
		cohortsByExp[expId][variant] = bucket
	end
	return bucket
end

local function computeMedian(values: { number }): number
	local n = #values
	if n == 0 then
		return 0
	end
	local sorted = table.clone(values)
	table.sort(sorted)
	local mid = math.floor(n / 2)
	if n % 2 == 1 then
		return sorted[mid + 1]
	end
	return (sorted[mid] + sorted[mid + 1]) * 0.5
end

local function round2(v: number): number
	return math.floor(v * 100 + 0.5) / 100
end

function TelemetryAggregator.SetWebhookUrl(url: string?)
	webhookUrl = url
end

function TelemetryAggregator.StartSession(userId: number, profile: PlayerProfile)
	local highestSup = 1
	for tier = 13, 1, -1 do
		if (profile.Suppliers[tier] or 0) > 0 then
			highestSup = tier
			break
		end
	end
	activeSessions[userId] = {
		UserId = userId,
		JoinTime = os.clock(),
		Experiments = table.clone(profile.Experiments),
		MergesCount = 0,
		SupplierHiresCount = 0,
		HighestSupplierTier = highestSup,
		ReachedFirstMerge = false,
		UnlockedConveyor = profile.UnlockedPads["z1b_intake_conveyor"] == true,
		TutorialCompleted = profile.TutorialCompleted,
		KitchenStallSec = 0,
		RobuxSpent = 0,
		Reached5m = false,
		Reached15m = false,
		Reached30m = false,
	}
end

function TelemetryAggregator.TickSession(userId: number, dt: number, isKitchenStalled: boolean)
	local s = activeSessions[userId]
	if not s then
		return
	end
	local elapsed = os.clock() - s.JoinTime
	if elapsed >= 300 then
		s.Reached5m = true
	end
	if elapsed >= 900 then
		s.Reached15m = true
	end
	if elapsed >= 1800 then
		s.Reached30m = true
	end
	if isKitchenStalled then
		s.KitchenStallSec += dt
	end
end

function TelemetryAggregator.RecordMerge(userId: number)
	local s = activeSessions[userId]
	if s then
		s.MergesCount += 1
		s.ReachedFirstMerge = true
	end
end

function TelemetryAggregator.RecordSupplierHire(userId: number, highestTierNow: number)
	local s = activeSessions[userId]
	if s then
		s.SupplierHiresCount += 1
		if highestTierNow > s.HighestSupplierTier then
			s.HighestSupplierTier = highestTierNow
		end
	end
end

function TelemetryAggregator.RecordConveyorUnlock(userId: number)
	local s = activeSessions[userId]
	if s then
		s.UnlockedConveyor = true
	end
end

function TelemetryAggregator.RecordTutorialComplete(userId: number)
	local s = activeSessions[userId]
	if s then
		s.TutorialCompleted = true
	end
end

function TelemetryAggregator.RecordGamepassPurchase(userId: number, priceRobux: number)
	local s = activeSessions[userId]
	if s then
		s.RobuxSpent += priceRobux
	end
end

function TelemetryAggregator.EndSession(userId: number)
	local s = activeSessions[userId]
	if not s then
		return
	end
	activeSessions[userId] = nil

	local sessionSec = math.max(1, os.clock() - s.JoinTime)
	local sessionMin = sessionSec / 60
	local mergesPerMin = s.MergesCount / math.max(0.1, sessionMin)

	-- Only tally player into the 1-2 experiments they are actually enrolled in (zero cohort dilution!)
	local enrolledIds = ExperimentConfig.GetEnrolledExperimentIds(s.Experiments)
	for _, expId in ipairs(enrolledIds) do
		local expDef = ExperimentConfig.ById[expId]
		if expDef then
			local variant = s.Experiments[expDef.Id] or expDef.VariantA
			local b = getOrCreateBucket(expDef.Id, variant)
			b.players += 1
			table.insert(b.sessionDurationsMin, sessionMin)
			b.totalMergesPerMin += mergesPerMin
			b.totalSupplierHires += s.SupplierHiresCount
			b.totalHighestSupplierTier += s.HighestSupplierTier
			if s.Reached5m then b.reached5mCount += 1 end
			if s.Reached15m then b.reached15mCount += 1 end
			if s.Reached30m then b.reached30mCount += 1 end
			if s.ReachedFirstMerge then b.reachedFirstMergeCount += 1 end
			if s.UnlockedConveyor then b.unlockedConveyorCount += 1 end
			if s.TutorialCompleted then b.tutorialCompletedCount += 1 end
			b.totalStallSec += s.KitchenStallSec
			b.totalSessionSec += sessionSec
			if s.RobuxSpent > 0 then
				b.purchasersCount += 1
				b.totalRobux += s.RobuxSpent
			end
		end
	end
end

-- Produces the standardized AI-Ready JSON cohort summary table (GDD §8B + EXP-07 Supply-Demand KPIs)
function TelemetryAggregator.BuildCohortReport(experimentId: string, dateRange: string?): { [string]: any }
	local buckets = cohortsByExp[experimentId] or {}
	local cohortsOut: { [string]: any } = {}
	for variant, b in pairs(buckets) do
		local p = math.max(1, b.players)
		local avgStallPct = if b.totalSessionSec > 0 then (b.totalStallSec / b.totalSessionSec) * 100 else 0
		cohortsOut[variant] = {
			players = b.players,
			median_session_min = round2(computeMedian(b.sessionDurationsMin)),
			retention_5m_pct = round2((b.reached5mCount / p) * 100),
			retention_15m_pct = round2((b.reached15mCount / p) * 100),
			retention_30m_pct = round2((b.reached30mCount / p) * 100),
			avg_merges_per_min = round2(b.totalMergesPerMin / p),
			avg_supplier_hires = round2(b.totalSupplierHires / p),
			avg_highest_supplier_tier = round2(b.totalHighestSupplierTier / p),
			pct_reached_first_merge = round2((b.reachedFirstMergeCount / p) * 100),
			pct_unlocked_conveyor = round2((b.unlockedConveyorCount / p) * 100),
			tutorial_completion_pct = round2((b.tutorialCompletedCount / p) * 100),
			supply_idle_downtime_pct = round2(avgStallPct),
			avg_kitchen_stall_sec = round2(b.totalStallSec / p),
			gamepass_conversion_pct = round2((b.purchasersCount / p) * 100),
			arpdau_robux = round2(b.totalRobux / p),
		}
	end

	return {
		schema_version = "1.1-ai-ready-2layer",
		experiment_id = experimentId,
		date_range = dateRange or os.date("!%Y-%m-%d"),
		cohorts = cohortsOut,
	}
end

function TelemetryAggregator.SerializeJSON(experimentId: string, dateRange: string?): string
	local report = TelemetryAggregator.BuildCohortReport(experimentId, dateRange)
	return HttpService:JSONEncode(report)
end

function TelemetryAggregator.FlushWebhookAsync(experimentId: string)
	if not webhookUrl or webhookUrl == "" then
		return
	end
	local payload = TelemetryAggregator.SerializeJSON(experimentId)
	pcall(function()
		HttpService:PostAsync(webhookUrl :: string, payload, Enum.HttpContentType.ApplicationJson)
	end)
end

return TelemetryAggregator
