--!strict
-- Decoupled Playable Customer Mode & Social Visiting Service (TRAP 8 STRICTLY ENFORCED!)
-- * Strictly READ-ONLY against host plot tables: a visitor dipping meat or disconnecting mid-meal
--   NEVER locks a host's table or alters NPC seating!
-- * Features: "7-Up, 8-Down" boiling timing bonuses, Spice Tolerance Meter + Sour Plum Juice (-40%)
--   & Ice Jelly / Bingfen (-60%) cool-downs, Server-Wide Spice Leaderboard, and 1-5 Star Peer Reviews.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared.Net.Remotes)

local DataService = require(script.Parent.DataService)
local ExperimentService = require(script.Parent.ExperimentService)
local TelemetryAggregator = require(script.Parent.TelemetryAggregator)
local PlotService = require(script.Parent.PlotService)

type CustomerSession = {
	HostPlotIndex: number,
	HostUserId: number,
	HeatPercent: number, -- 0..100 Spice Tolerance Meter
	CurrentStreak: number,
	DipsCompleted: number,
	SessionStartClock: number,
	LastDipTime: number,
	LastCoolTime: number,
}

local CustomerModeService = {}

local sessions: { [number]: CustomerSession } = {}
local reviewedHostToday: { [string]: number } = {} -- Key: "visitorId:hostId" -> timestamp
local REVIEW_COOLDOWN_SEC = 3600
local DIP_CYCLE_SPEED = 0.55 -- Matches CustomerModeUI sweep rate (server-authoritative timing!)
local PERFECT_MIN_PHASE = 0.65
local PERFECT_MAX_PHASE = 0.87
local MAX_STREAK_PAYOUT_CAP = 20
local MAX_DIPS_PER_SESSION = 30

local COOLERS = {
	SourPlumJuice = { HeatReduction = 40, Cost = 25 },
	IceJelly = { HeatReduction = 60, Cost = 35 },
}

local function isFiniteNumber(v: any): boolean
	return type(v) == "number" and v == v and v ~= math.huge and v ~= -math.huge
end

local function broadcastSpiceLeaderboard()
	local board = {}
	for _, p in ipairs(Players:GetPlayers()) do
		local prof = DataService.GetProfile(p.UserId)
		if prof then
			table.insert(board, {
				UserId = p.UserId,
				DisplayName = p.DisplayName,
				BestStreak = prof.SpiceBestStreak or 0,
			})
		end
	end
	table.sort(board, function(a, b)
		return a.BestStreak > b.BestStreak
	end)
	Remotes.GetEvent(Remotes.Events.SpiceLeaderboardSync):FireAllClients(board)
end

local function syncSession(player: Player)
	local s = sessions[player.UserId]
	local phase = if s then ((os.clock() - s.SessionStartClock) * DIP_CYCLE_SPEED) % 1.0 else 0
	Remotes.GetEvent(Remotes.Events.CustomerModeState):FireClient(player, if s then {
		Active = true,
		HostPlotIndex = s.HostPlotIndex,
		HostUserId = s.HostUserId,
		HeatPercent = s.HeatPercent,
		CurrentStreak = s.CurrentStreak,
		Phase = phase,
		CycleSpeed = DIP_CYCLE_SPEED,
		DipsRemaining = math.max(0, MAX_DIPS_PER_SESSION - s.DipsCompleted),
	} else { Active = false })
end

function CustomerModeService.Init()
	-- Enter [DINE HERE!] Customer Mode (strictly read-only check on target plot; blocks own-plot farming!)
	Remotes.GetEvent(Remotes.Events.RequestEnterCustomerMode).OnServerEvent:Connect(function(player: Player, plotIndex: any)
		if not isFiniteNumber(plotIndex) then
			return
		end
		local plot = PlotService.GetPlotByIndex(math.floor(plotIndex))
		if not plot or not plot.OwnerUserId then
			return
		end
		-- C3 Fix: Block own-plot Customer Mode farming
		if plot.OwnerUserId == player.UserId then
			return
		end
		local char = player.Character
		if char then
			local root = char:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not root or (root.Position - plot.DineHerePos).Magnitude > 22 then
				return
			end
		end

		sessions[player.UserId] = {
			HostPlotIndex = plot.PlotIndex,
			HostUserId = plot.OwnerUserId,
			HeatPercent = 15,
			CurrentStreak = 0,
			DipsCompleted = 0,
			SessionStartClock = os.clock(),
			LastDipTime = 0,
			LastCoolTime = 0,
		}
		local visitorProf = DataService.GetProfile(player.UserId)
		if visitorProf then
			visitorProf.ActivityCounts = visitorProf.ActivityCounts or {}
			visitorProf.ActivityCounts["customer_mode"] = (visitorProf.ActivityCounts["customer_mode"] or 0) + 1
			if type(ExperimentService.LogActiveGameplayProgress) == "function" then
				ExperimentService.LogActiveGameplayProgress(player, visitorProf)
			end
		end
		if type(TelemetryAggregator.RecordActivity) == "function" then
			TelemetryAggregator.RecordActivity(player.UserId, "customer_mode")
		end
		syncSession(player)
	end)

	-- Exit Customer Mode cleanly
	Remotes.GetEvent(Remotes.Events.RequestExitCustomerMode).OnServerEvent:Connect(function(player: Player)
		sessions[player.UserId] = nil
		syncSession(player)
	end)

	-- C3 Fix: "7-Up, 8-Down" Circular Cooking Timing Result (100% SERVER-TIMED — ignores client "Perfect" claim!)
	Remotes.GetEvent(Remotes.Events.RequestCustomerDipResult).OnServerEvent:Connect(function(player: Player, _ignoredClientQuality: any)
		local s = sessions[player.UserId]
		local prof = DataService.GetProfile(player.UserId)
		if not s or not prof then
			return
		end
		if s.DipsCompleted >= MAX_DIPS_PER_SESSION then
			return
		end
		local now = os.clock()
		if (now - s.LastDipTime) < 1.5 then
			return
		end
		s.LastDipTime = now
		s.DipsCompleted += 1

		-- Server computes the authoritative cursor phase directly from SessionStartClock!
		local serverPhase = ((now - s.SessionStartClock) * DIP_CYCLE_SPEED) % 1.0
		local isPerfect = (serverPhase >= PERFECT_MIN_PHASE and serverPhase <= PERFECT_MAX_PHASE)
		if isPerfect then
			s.CurrentStreak += 1
			s.HeatPercent = math.min(100, s.HeatPercent + 18)
			local cappedStreak = math.min(s.CurrentStreak, MAX_STREAK_PAYOUT_CAP)
			local bonus = 45 + cappedStreak * 15
			prof.Cash += bonus
			prof.LifetimeCashEarned = (prof.LifetimeCashEarned or 0) + bonus
			if s.CurrentStreak > prof.SpiceBestStreak then
				prof.SpiceBestStreak = s.CurrentStreak
				broadcastSpiceLeaderboard()
			end
			if s.HeatPercent >= 100 then
				-- Spice burnout resets streak cleanly (encourages Sour Plum Juice / Ice Jelly cool-downs!)
				s.CurrentStreak = 0
				s.HeatPercent = 65
			end
		else
			s.CurrentStreak = 0
			s.HeatPercent = math.min(100, s.HeatPercent + 8)
		end

		syncSession(player)
		DataService.SyncProfile(player)
	end)

	-- Spice Tolerance Cool-Down (Sour Plum Juice -40% / Ice Jelly -60%)
	Remotes.GetEvent(Remotes.Events.RequestCustomerCoolDown).OnServerEvent:Connect(function(player: Player, itemKey: any)
		local s = sessions[player.UserId]
		local prof = DataService.GetProfile(player.UserId)
		local item = if type(itemKey) == "string" then COOLERS[itemKey] else nil
		if not s or not prof or not item then
			return
		end
		local now = os.clock()
		if (now - s.LastCoolTime) < 1.0 or prof.Cash < item.Cost then
			return
		end
		s.LastCoolTime = now
		prof.Cash -= item.Cost
		s.HeatPercent = math.max(0, s.HeatPercent - item.HeatReduction)
		syncSession(player)
		DataService.SyncProfile(player)
	end)

	-- 1-5 Star Peer Review (C4 Fix: strictly reject NaN/Inf; High #4: always exit session cleanly on submit)
	Remotes.GetEvent(Remotes.Events.RequestSubmitPeerReview).OnServerEvent:Connect(function(player: Player, stars: any)
		local s = sessions[player.UserId]
		local visitorProf = DataService.GetProfile(player.UserId)
		if not s or not visitorProf then
			return
		end
		if not isFiniteNumber(stars) then
			return
		end
		-- Prevent self-review farming
		if s.HostUserId == player.UserId then
			sessions[player.UserId] = nil
			syncSession(player)
			return
		end
		local clampedStars = math.clamp(math.floor(stars + 0.5), 1, 5)
		local key = string.format("%d:%d", player.UserId, s.HostUserId)
		local now = os.time()
		if (now - (reviewedHostToday[key] or 0)) < REVIEW_COOLDOWN_SEC then
			-- Already reviewed this host recently: still exit Customer Mode cleanly so UI never locks (High #4)
			sessions[player.UserId] = nil
			syncSession(player)
			return
		end
		reviewedHostToday[key] = now

		-- Reward Visitor
		local visitorBonus = 250
		visitorProf.Cash += visitorBonus
		visitorProf.LifetimeCashEarned = (visitorProf.LifetimeCashEarned or 0) + visitorBonus
		visitorProf.ReviewsSubmitted += 1
		ExperimentService.LogCustomMetric(player, visitorProf, "PeerReviewSubmitted", clampedStars)
		DataService.SyncProfile(player)

		-- Reward Host (if still in server)
		local hostPlayer = Players:GetPlayerByUserId(s.HostUserId)
		local hostProf = DataService.GetProfile(s.HostUserId)
		if hostPlayer and hostProf then
			hostProf.ReviewScoreSum += clampedStars
			hostProf.ReviewCount += 1
			hostProf.StarRating = math.floor((hostProf.ReviewScoreSum / hostProf.ReviewCount) * 10 + 0.5) / 10
			local hostBonus = clampedStars * 75
			hostProf.Cash += hostBonus
			hostProf.LifetimeCashEarned = (hostProf.LifetimeCashEarned or 0) + hostBonus
			DataService.SyncProfile(hostPlayer)
		end

		sessions[player.UserId] = nil
		syncSession(player)
	end)
end

function CustomerModeService.CleanupPlayer(userId: number)
	sessions[userId] = nil
end

return CustomerModeService
