--!strict
-- AI-Ready Telemetry Aggregator (GDD §8B Standardized JSON Cohort Export — v1.2 Full Funnel & Per-Pad Edition)
-- Tracks per A/B experiment cohort across all 7 experiments (EXP-01..EXP-07):
--   * Core retention (5m/15m/30m), median session duration, merges/min, supply idle downtime %, ARPDAU & conversion
--   * Tutorial step funnel (step_1..step_8 reach %, completion %, skip %, median completion seconds)
--   * Per-button / per-upgrade purchase stats (count & % of players who bought EVERY individual padId)
--   * Floor & zone unlock funnels (Zone 1B, Floor 1 Complete, Floor 2, Floor 3, Presidential + median time-to-unlock)
--   * Merge telemetry (total, cascades, Supplier merges by tier T2..T13, Staff merges by role)
--   * Active gameplay participation (Cook Special, Pour Soup, Clear Table, Table Perks, Bian Lian, Customer Mode, etc.)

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
	CascadeMergesCount: number,
	SupplierMergesByTier: { [string]: number },
	StaffMergesByRole: { [string]: number },
	SupplierHiresCount: number,
	HighestSupplierTier: number,
	ReachedFirstMerge: boolean,
	UnlockedConveyor: boolean,
	TutorialCompleted: boolean,
	TutorialSkipped: boolean,
	TutorialDurationSec: number?,
	TutorialStepsReached: { [number]: boolean },
	PadsPurchasedCounts: { [string]: number },
	UniquePadsUnlocked: number,
	FloorMilestonesMin: { [string]: number },
	ActivityCounts: { [string]: number },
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
	totalMerges: number,
	totalCascadeMerges: number,
	supplierMergesByTier: { [string]: number },
	staffMergesByRole: { [string]: number },
	totalSupplierHires: number,
	totalHighestSupplierTier: number,
	reached5mCount: number,
	reached15mCount: number,
	reached30mCount: number,
	reachedFirstMergeCount: number,
	unlockedConveyorCount: number,
	tutorialCompletedCount: number,
	tutorialSkippedCount: number,
	tutorialDurationsSec: { number },
	tutorialStepReachCounts: { [number]: number },
	padBuyersCount: { [string]: number },
	padPurchasesTotal: { [string]: number },
	totalUniquePadsUnlocked: number,
	floorMilestoneCounts: { [string]: number },
	floorMilestoneTimesMin: { [string]: { number } },
	activityPlayersCount: { [string]: number },
	activityEventsTotal: { [string]: number },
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
			totalMerges = 0,
			totalCascadeMerges = 0,
			supplierMergesByTier = {},
			staffMergesByRole = {},
			totalSupplierHires = 0,
			totalHighestSupplierTier = 0,
			reached5mCount = 0,
			reached15mCount = 0,
			reached30mCount = 0,
			reachedFirstMergeCount = 0,
			unlockedConveyorCount = 0,
			tutorialCompletedCount = 0,
			tutorialSkippedCount = 0,
			tutorialDurationsSec = {},
			tutorialStepReachCounts = {},
			padBuyersCount = {},
			padPurchasesTotal = {},
			totalUniquePadsUnlocked = 0,
			floorMilestoneCounts = {},
			floorMilestoneTimesMin = {},
			activityPlayersCount = {},
			activityEventsTotal = {},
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

local function countUnlockedPads(unlockedPads: { [string]: boolean }?): number
	if not unlockedPads then
		return 0
	end
	local count = 0
	for _, isUnlocked in pairs(unlockedPads) do
		if isUnlocked then
			count += 1
		end
	end
	return count
end

function TelemetryAggregator.SetWebhookUrl(url: string?)
	webhookUrl = url
end

function TelemetryAggregator.ResetAll()
	table.clear(activeSessions)
	table.clear(cohortsByExp)
end

function TelemetryAggregator.StartSession(userId: number, profile: PlayerProfile)
	local highestSup = 1
	for tier = 13, 1, -1 do
		if (profile.Suppliers[tier] or 0) > 0 then
			highestSup = tier
			break
		end
	end

	local initialPads: { [string]: number } = {}
	if profile.UnlockedPads then
		for padId, unlocked in pairs(profile.UnlockedPads) do
			if unlocked then
				initialPads[padId] = 1
			end
		end
	end

	activeSessions[userId] = {
		UserId = userId,
		JoinTime = os.clock(),
		Experiments = table.clone(profile.Experiments),
		MergesCount = 0,
		CascadeMergesCount = 0,
		SupplierMergesByTier = {},
		StaffMergesByRole = {},
		SupplierHiresCount = 0,
		HighestSupplierTier = highestSup,
		ReachedFirstMerge = false,
		UnlockedConveyor = profile.UnlockedPads["z1b_intake_conveyor"] == true,
		TutorialCompleted = profile.TutorialCompleted,
		TutorialSkipped = false,
		TutorialDurationSec = nil,
		TutorialStepsReached = { [1] = true },
		PadsPurchasedCounts = initialPads,
		UniquePadsUnlocked = countUnlockedPads(profile.UnlockedPads),
		FloorMilestonesMin = {},
		ActivityCounts = {},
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

function TelemetryAggregator.RecordMergeDetail(userId: number, category: string, role: string?, toTier: number, cascadeDepth: number?)
	local s = activeSessions[userId]
	if not s then
		return
	end
	s.MergesCount += 1
	s.ReachedFirstMerge = true
	if (cascadeDepth or 1) >= 2 then
		s.CascadeMergesCount += 1
	end
	if category == "Supplier" then
		local tierKey = "T" .. tostring(math.floor(toTier))
		s.SupplierMergesByTier[tierKey] = (s.SupplierMergesByTier[tierKey] or 0) + 1
		if toTier > s.HighestSupplierTier then
			s.HighestSupplierTier = toTier
		end
	else
		local roleKey = role or "Staff"
		s.StaffMergesByRole[roleKey] = (s.StaffMergesByRole[roleKey] or 0) + 1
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

function TelemetryAggregator.RecordPadPurchase(userId: number, padId: string, _zone: string?, uniqueUnlockedCount: number?)
	local s = activeSessions[userId]
	if not s then
		return
	end
	s.PadsPurchasedCounts[padId] = (s.PadsPurchasedCounts[padId] or 0) + 1
	if uniqueUnlockedCount ~= nil and uniqueUnlockedCount > s.UniquePadsUnlocked then
		s.UniquePadsUnlocked = uniqueUnlockedCount
	end
end

function TelemetryAggregator.RecordFloorMilestone(userId: number, milestoneKey: string)
	local s = activeSessions[userId]
	if not s then
		return
	end
	if s.FloorMilestonesMin[milestoneKey] == nil then
		local elapsedMin = math.max(0, (os.clock() - s.JoinTime) / 60)
		s.FloorMilestonesMin[milestoneKey] = round2(elapsedMin)
	end
end

function TelemetryAggregator.RecordConveyorUnlock(userId: number)
	local s = activeSessions[userId]
	if s then
		s.UnlockedConveyor = true
		TelemetryAggregator.RecordFloorMilestone(userId, "conveyor_afk")
	end
end

function TelemetryAggregator.RecordTutorialStep(userId: number, stepNumber: number)
	local s = activeSessions[userId]
	if not s then
		return
	end
	s.TutorialStepsReached[math.floor(stepNumber)] = true
end

function TelemetryAggregator.RecordTutorialComplete(userId: number, skipped: boolean?)
	local s = activeSessions[userId]
	if not s then
		return
	end
	s.TutorialCompleted = true
	if skipped == true then
		s.TutorialSkipped = true
	else
		s.TutorialStepsReached[8] = true
		if s.TutorialDurationSec == nil then
			s.TutorialDurationSec = math.max(1, os.clock() - s.JoinTime)
		end
	end
end

function TelemetryAggregator.RecordActivity(userId: number, activityKind: string)
	local s = activeSessions[userId]
	if not s then
		return
	end
	s.ActivityCounts[activityKind] = (s.ActivityCounts[activityKind] or 0) + 1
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
			b.totalMerges += s.MergesCount
			b.totalCascadeMerges += s.CascadeMergesCount
			for tierKey, cnt in pairs(s.SupplierMergesByTier) do
				b.supplierMergesByTier[tierKey] = (b.supplierMergesByTier[tierKey] or 0) + cnt
			end
			for roleKey, cnt in pairs(s.StaffMergesByRole) do
				b.staffMergesByRole[roleKey] = (b.staffMergesByRole[roleKey] or 0) + cnt
			end

			b.totalSupplierHires += s.SupplierHiresCount
			b.totalHighestSupplierTier += s.HighestSupplierTier
			if s.Reached5m then b.reached5mCount += 1 end
			if s.Reached15m then b.reached15mCount += 1 end
			if s.Reached30m then b.reached30mCount += 1 end
			if s.ReachedFirstMerge then b.reachedFirstMergeCount += 1 end
			if s.UnlockedConveyor then b.unlockedConveyorCount += 1 end

			if s.TutorialCompleted then
				b.tutorialCompletedCount += 1
			end
			if s.TutorialSkipped then
				b.tutorialSkippedCount += 1
			end
			if s.TutorialDurationSec ~= nil then
				table.insert(b.tutorialDurationsSec, s.TutorialDurationSec)
			end
			for stepNum, reached in pairs(s.TutorialStepsReached) do
				if reached then
					b.tutorialStepReachCounts[stepNum] = (b.tutorialStepReachCounts[stepNum] or 0) + 1
				end
			end

			b.totalUniquePadsUnlocked += s.UniquePadsUnlocked
			for padId, cnt in pairs(s.PadsPurchasedCounts) do
				if cnt > 0 then
					b.padBuyersCount[padId] = (b.padBuyersCount[padId] or 0) + 1
					b.padPurchasesTotal[padId] = (b.padPurchasesTotal[padId] or 0) + cnt
				end
			end

			for milestoneKey, timeMin in pairs(s.FloorMilestonesMin) do
				b.floorMilestoneCounts[milestoneKey] = (b.floorMilestoneCounts[milestoneKey] or 0) + 1
				local list = b.floorMilestoneTimesMin[milestoneKey]
				if not list then
					list = {}
					b.floorMilestoneTimesMin[milestoneKey] = list
				end
				table.insert(list, timeMin)
			end

			for actKind, cnt in pairs(s.ActivityCounts) do
				if cnt > 0 then
					b.activityPlayersCount[actKind] = (b.activityPlayersCount[actKind] or 0) + 1
					b.activityEventsTotal[actKind] = (b.activityEventsTotal[actKind] or 0) + cnt
				end
			end

			b.totalStallSec += s.KitchenStallSec
			b.totalSessionSec += sessionSec
			if s.RobuxSpent > 0 then
				b.purchasersCount += 1
				b.totalRobux += s.RobuxSpent
			end
		end
	end
end

-- Produces the standardized AI-Ready JSON cohort summary table (GDD §8B + Full Funnel & Per-Pad KPIs)
function TelemetryAggregator.BuildCohortReport(experimentId: string, dateRange: string?): { [string]: any }
	local buckets = cohortsByExp[experimentId] or {}
	local cohortsOut: { [string]: any } = {}
	for variant, b in pairs(buckets) do
		local p = math.max(1, b.players)
		local avgStallPct = if b.totalSessionSec > 0 then (b.totalStallSec / b.totalSessionSec) * 100 else 0

		local tutorialStepPct: { [string]: number } = {}
		for stepNum, cnt in pairs(b.tutorialStepReachCounts) do
			tutorialStepPct["step_" .. tostring(stepNum)] = round2((cnt / p) * 100)
		end

		local padPurchasePct: { [string]: number } = {}
		local padPurchaseCounts: { [string]: number } = {}
		for padId, buyers in pairs(b.padBuyersCount) do
			padPurchasePct[padId] = round2((buyers / p) * 100)
			padPurchaseCounts[padId] = b.padPurchasesTotal[padId] or buyers
		end

		local floorUnlockPct: { [string]: number } = {}
		local floorMedianMin: { [string]: number } = {}
		for milestoneKey, cnt in pairs(b.floorMilestoneCounts) do
			floorUnlockPct[milestoneKey] = round2((cnt / p) * 100)
			local times = b.floorMilestoneTimesMin[milestoneKey]
			floorMedianMin[milestoneKey] = if times then round2(computeMedian(times)) else 0
		end

		local activityParticipationPct: { [string]: number } = {}
		local activityCounts: { [string]: number } = {}
		for actKind, buyers in pairs(b.activityPlayersCount) do
			activityParticipationPct[actKind] = round2((buyers / p) * 100)
			activityCounts[actKind] = b.activityEventsTotal[actKind] or buyers
		end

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
			-- v1.2 Granular Funnel & Upgrade Breakdowns (per A/B cohort!)
			tutorial = {
				completion_pct = round2((b.tutorialCompletedCount / p) * 100),
				skip_pct = round2((b.tutorialSkippedCount / p) * 100),
				median_completion_sec = round2(computeMedian(b.tutorialDurationsSec)),
				step_reach_pct = tutorialStepPct,
			},
			pads = {
				avg_unique_pads_unlocked = round2(b.totalUniquePadsUnlocked / p),
				purchase_pct_by_pad = padPurchasePct,
				purchase_count_by_pad = padPurchaseCounts,
			},
			floors = {
				unlock_pct = floorUnlockPct,
				median_time_to_unlock_min = floorMedianMin,
			},
			merges = {
				total_merges = b.totalMerges,
				avg_merges_per_player = round2(b.totalMerges / p),
				cascade_merges_total = b.totalCascadeMerges,
				supplier_merges_by_tier = table.clone(b.supplierMergesByTier),
				staff_merges_by_role = table.clone(b.staffMergesByRole),
			},
			activities = {
				participation_pct = activityParticipationPct,
				event_counts = activityCounts,
			},
		}
	end

	return {
		schema_version = "1.2-ai-ready-full-funnels",
		experiment_id = experimentId,
		date_range = dateRange or os.date("!%Y-%m-%d"),
		cohorts = cohortsOut,
	}
end

function TelemetryAggregator.GetActiveSessionInfo(userId: number): { JoinTime: number, KitchenStallSec: number, MergesCount: number, RobuxSpent: number }?
	local s = activeSessions[userId]
	if not s then
		return nil
	end
	return {
		JoinTime = s.JoinTime,
		KitchenStallSec = s.KitchenStallSec,
		MergesCount = s.MergesCount,
		RobuxSpent = s.RobuxSpent,
	}
end

local function cloneBucket(b: CohortBucket): CohortBucket
	local out: CohortBucket = {
		players = b.players,
		sessionDurationsMin = table.clone(b.sessionDurationsMin),
		totalMergesPerMin = b.totalMergesPerMin,
		totalMerges = b.totalMerges,
		totalCascadeMerges = b.totalCascadeMerges,
		supplierMergesByTier = table.clone(b.supplierMergesByTier),
		staffMergesByRole = table.clone(b.staffMergesByRole),
		totalSupplierHires = b.totalSupplierHires,
		totalHighestSupplierTier = b.totalHighestSupplierTier,
		reached5mCount = b.reached5mCount,
		reached15mCount = b.reached15mCount,
		reached30mCount = b.reached30mCount,
		reachedFirstMergeCount = b.reachedFirstMergeCount,
		unlockedConveyorCount = b.unlockedConveyorCount,
		tutorialCompletedCount = b.tutorialCompletedCount,
		tutorialSkippedCount = b.tutorialSkippedCount,
		tutorialDurationsSec = table.clone(b.tutorialDurationsSec),
		tutorialStepReachCounts = table.clone(b.tutorialStepReachCounts),
		padBuyersCount = table.clone(b.padBuyersCount),
		padPurchasesTotal = table.clone(b.padPurchasesTotal),
		totalUniquePadsUnlocked = b.totalUniquePadsUnlocked,
		floorMilestoneCounts = table.clone(b.floorMilestoneCounts),
		floorMilestoneTimesMin = {},
		activityPlayersCount = table.clone(b.activityPlayersCount),
		activityEventsTotal = table.clone(b.activityEventsTotal),
		totalStallSec = b.totalStallSec,
		totalSessionSec = b.totalSessionSec,
		purchasersCount = b.purchasersCount,
		totalRobux = b.totalRobux,
	}
	for k, list in pairs(b.floorMilestoneTimesMin) do
		out.floorMilestoneTimesMin[k] = table.clone(list)
	end
	return out
end

local function accumulateSessionIntoBucket(b: CohortBucket, s: SessionMetrics)
	local sessionSec = math.max(1, os.clock() - s.JoinTime)
	local sessionMin = sessionSec / 60
	local mergesPerMin = s.MergesCount / math.max(0.1, sessionMin)
	b.players += 1
	table.insert(b.sessionDurationsMin, sessionMin)
	b.totalMergesPerMin += mergesPerMin
	b.totalMerges += s.MergesCount
	b.totalCascadeMerges += s.CascadeMergesCount
	for tierKey, cnt in pairs(s.SupplierMergesByTier) do
		b.supplierMergesByTier[tierKey] = (b.supplierMergesByTier[tierKey] or 0) + cnt
	end
	for roleKey, cnt in pairs(s.StaffMergesByRole) do
		b.staffMergesByRole[roleKey] = (b.staffMergesByRole[roleKey] or 0) + cnt
	end
	b.totalSupplierHires += s.SupplierHiresCount
	b.totalHighestSupplierTier += s.HighestSupplierTier
	if s.Reached5m or sessionSec >= 300 then b.reached5mCount += 1 end
	if s.Reached15m or sessionSec >= 900 then b.reached15mCount += 1 end
	if s.Reached30m or sessionSec >= 1800 then b.reached30mCount += 1 end
	if s.ReachedFirstMerge then b.reachedFirstMergeCount += 1 end
	if s.UnlockedConveyor then b.unlockedConveyorCount += 1 end
	if s.TutorialCompleted then b.tutorialCompletedCount += 1 end
	if s.TutorialSkipped then b.tutorialSkippedCount += 1 end
	if s.TutorialDurationSec ~= nil then
		table.insert(b.tutorialDurationsSec, s.TutorialDurationSec)
	end
	for stepNum, reached in pairs(s.TutorialStepsReached) do
		if reached then
			b.tutorialStepReachCounts[stepNum] = (b.tutorialStepReachCounts[stepNum] or 0) + 1
		end
	end
	b.totalUniquePadsUnlocked += s.UniquePadsUnlocked
	for padId, cnt in pairs(s.PadsPurchasedCounts) do
		if cnt > 0 then
			b.padBuyersCount[padId] = (b.padBuyersCount[padId] or 0) + 1
			b.padPurchasesTotal[padId] = (b.padPurchasesTotal[padId] or 0) + cnt
		end
	end
	for milestoneKey, timeMin in pairs(s.FloorMilestonesMin) do
		b.floorMilestoneCounts[milestoneKey] = (b.floorMilestoneCounts[milestoneKey] or 0) + 1
		local list = b.floorMilestoneTimesMin[milestoneKey]
		if not list then
			list = {}
			b.floorMilestoneTimesMin[milestoneKey] = list
		end
		table.insert(list, timeMin)
	end
	for actKind, cnt in pairs(s.ActivityCounts) do
		if cnt > 0 then
			b.activityPlayersCount[actKind] = (b.activityPlayersCount[actKind] or 0) + 1
			b.activityEventsTotal[actKind] = (b.activityEventsTotal[actKind] or 0) + cnt
		end
	end
	b.totalStallSec += s.KitchenStallSec
	b.totalSessionSec += sessionSec
	if s.RobuxSpent > 0 then
		b.purchasersCount += 1
		b.totalRobux += s.RobuxSpent
	end
end

-- Non-destructive live snapshot combining ended sessions + currently active players (for in-game Admin Panel)
function TelemetryAggregator.BuildLiveAllExperimentsReport(dateRange: string?): { [string]: any }
	local savedCohorts = cohortsByExp
	local merged: { [string]: { [string]: CohortBucket } } = {}
	for expId, variants in pairs(savedCohorts) do
		merged[expId] = {}
		for variant, b in pairs(variants) do
			merged[expId][variant] = cloneBucket(b)
		end
	end
	cohortsByExp = merged
	for _, s in pairs(activeSessions) do
		local enrolledIds = ExperimentConfig.GetEnrolledExperimentIds(s.Experiments)
		for _, expId in ipairs(enrolledIds) do
			local expDef = ExperimentConfig.ById[expId]
			if expDef then
				local variant = s.Experiments[expDef.Id] or expDef.VariantA
				local b = getOrCreateBucket(expDef.Id, variant)
				accumulateSessionIntoBucket(b, s)
			end
		end
	end
	local report = TelemetryAggregator.BuildAllExperimentsReport(dateRange)
	cohortsByExp = savedCohorts
	return report
end

function TelemetryAggregator.BuildAllExperimentsReport(dateRange: string?): { [string]: any }
	local byExp: { [string]: any } = {}
	for _, expDef in ipairs(ExperimentConfig.Definitions) do
		byExp[expDef.Id] = TelemetryAggregator.BuildCohortReport(expDef.Id, dateRange)
	end
	return {
		schema_version = "1.2-ai-ready-full-funnels",
		date_range = dateRange or os.date("!%Y-%m-%d"),
		experiments = byExp,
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
