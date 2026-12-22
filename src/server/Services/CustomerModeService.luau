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
local PlotService = require(script.Parent.PlotService)

type CustomerSession = {
	HostPlotIndex: number,
	HostUserId: number,
	HeatPercent: number, -- 0..100 Spice Tolerance Meter
	CurrentStreak: number,
	LastDipTime: number,
	LastCoolTime: number,
}

local CustomerModeService = {}

local sessions: { [number]: CustomerSession } = {}
local reviewedHostToday: { [string]: number } = {} -- Key: "visitorId:hostId" -> timestamp
local REVIEW_COOLDOWN_SEC = 3600

local COOLERS = {
	SourPlumJuice = { HeatReduction = 40, Cost = 25 },
	IceJelly = { HeatReduction = 60, Cost = 35 },
}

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
	Remotes.GetEvent(Remotes.Events.CustomerModeState):FireClient(player, if s then {
		Active = true,
		HostPlotIndex = s.HostPlotIndex,
		HostUserId = s.HostUserId,
		HeatPercent = s.HeatPercent,
		CurrentStreak = s.CurrentStreak,
	} else { Active = false })
end

function CustomerModeService.Init()
	-- Enter [DINE HERE!] Customer Mode (strictly read-only check on target plot!)
	Remotes.GetEvent(Remotes.Events.RequestEnterCustomerMode).OnServerEvent:Connect(function(player: Player, plotIndex: any)
		if type(plotIndex) ~= "number" then
			return
		end
		local plot = PlotService.GetPlotByIndex(math.floor(plotIndex))
		if not plot or not plot.OwnerUserId then
			return
		end
		local char = player.Character
		local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
		if root and (root.Position - plot.DineHerePos).Magnitude > 22 then
			return
		end

		sessions[player.UserId] = {
			HostPlotIndex = plot.PlotIndex,
			HostUserId = plot.OwnerUserId,
			HeatPercent = 15,
			CurrentStreak = 0,
			LastDipTime = 0,
			LastCoolTime = 0,
		}
		syncSession(player)
	end)

	-- Exit Customer Mode cleanly
	Remotes.GetEvent(Remotes.Events.RequestExitCustomerMode).OnServerEvent:Connect(function(player: Player)
		sessions[player.UserId] = nil
		syncSession(player)
	end)

	-- "7-Up, 8-Down" Circular Cooking Timing Result (server validates cadence & heat bounds)
	Remotes.GetEvent(Remotes.Events.RequestCustomerDipResult).OnServerEvent:Connect(function(player: Player, quality: any)
		local s = sessions[player.UserId]
		local prof = DataService.GetProfile(player.UserId)
		if not s or not prof then
			return
		end
		local now = os.clock()
		if (now - s.LastDipTime) < 1.5 then
			return
		end
		s.LastDipTime = now

		local isPerfect = (quality == "Perfect")
		if isPerfect then
			s.CurrentStreak += 1
			s.HeatPercent = math.min(100, s.HeatPercent + 18)
			local bonus = 45 + s.CurrentStreak * 20
			prof.Cash += bonus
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

	-- 1-5 Star Peer Review (rate-limited, rewards both visitor and host!)
	Remotes.GetEvent(Remotes.Events.RequestSubmitPeerReview).OnServerEvent:Connect(function(player: Player, stars: any)
		local s = sessions[player.UserId]
		local visitorProf = DataService.GetProfile(player.UserId)
		if not s or not visitorProf or type(stars) ~= "number" then
			return
		end
		-- Prevent self-review farming
		if s.HostUserId == player.UserId then
			return
		end
		local clampedStars = math.clamp(math.floor(stars + 0.5), 1, 5)
		local key = string.format("%d:%d", player.UserId, s.HostUserId)
		local now = os.time()
		if (now - (reviewedHostToday[key] or 0)) < REVIEW_COOLDOWN_SEC then
			return
		end
		reviewedHostToday[key] = now

		-- Reward Visitor
		local visitorBonus = 250
		visitorProf.Cash += visitorBonus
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
			hostProf.Cash += clampedStars * 75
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
