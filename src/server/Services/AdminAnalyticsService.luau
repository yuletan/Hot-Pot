--!strict
-- Server-Authoritative Owner/Admin Live Analytics & Read-Only DataStore Inspector Service
-- * STRICT ZERO-TRUST ACCESS: Every RemoteFunction checks AdminAnalyticsService.IsAdmin(player)
--   on the server. Regular players NEVER see the Admin button and receive nil on direct invoke.
-- * Authorized Admins:
--     1. Game Creator (UserId == game.CreatorId when CreatorType == User)
--     2. Roblox Studio playtest (RunService:IsStudio())
--     3. Group Owner/Admin (rank >= 254 when CreatorType == Group)
--     4. Explicit whitelist ADMIN_USER_IDS below (add co-dev / tester UserIds here)
-- * Strictly READ-ONLY DataStore lookups (never mutates saves or touches session locks!).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local FoodConfig = require(Shared.Config.FoodConfig)
local PadConfig = require(Shared.Config.PadConfig)
local StaffConfig = require(Shared.Config.StaffConfig)
local SupplierConfig = require(Shared.Config.SupplierConfig)
local Remotes = require(Shared.Net.Remotes)

local DataService = require(script.Parent.DataService)
local PlotService = require(script.Parent.PlotService)
local TelemetryAggregator = require(script.Parent.TelemetryAggregator)

local AdminAnalyticsService = {}

-- Add any extra developer / tester Roblox UserIds here!
local ADMIN_USER_IDS: { [number]: boolean } = {
	-- [123456789] = true,
}

local GROUP_ADMIN_MIN_RANK = 254
local LOOKUP_COOLDOWN_SEC = 1.0
local serverStartClock = os.clock()
local lastLookupByAdmin: { [number]: number } = {}

function AdminAnalyticsService.IsAdmin(player: Player): boolean
	if not player then
		return false
	end
	if ADMIN_USER_IDS[player.UserId] then
		return true
	end
	if RunService:IsStudio() then
		return true
	end
	if game.CreatorType == Enum.CreatorType.User and game.CreatorId > 0 and player.UserId == game.CreatorId then
		return true
	end
	if game.CreatorType == Enum.CreatorType.Group and game.CreatorId > 0 then
		local ok, rank = pcall(function()
			return player:GetRankInGroup(game.CreatorId)
		end)
		if ok and type(rank) == "number" and rank >= GROUP_ADMIN_MIN_RANK then
			return true
		end
	end
	return false
end

local function computeProfileProgress(profile: any): (number, number, { string })
	local unlocked = profile.UnlockedPads or {}
	local count = 0
	local highestFloor = 1
	local unlockedList: { string } = {}
	for _, spec in ipairs(PadConfig.Pads) do
		if not spec.Repeatable and unlocked[spec.Id] then
			count += 1
			table.insert(unlockedList, string.format("#%02d %s (%s)", spec.Order or 0, spec.DisplayName, spec.Zone))
		end
	end
	if unlocked["z3_rooftop_unlock"] then
		highestFloor = 3
	elseif unlocked["z2_mezzanine_unlock"] then
		highestFloor = 2
	end
	return count, highestFloor, unlockedList
end

local function summarizeProfileDetailed(userId: number, displayName: string, username: string, status: string, profile: any): { [string]: any }
	local padsCount, highestFloor, unlockedList = computeProfileProgress(profile)
	local highestSupplier = SupplierConfig.GetHighestTier(profile.Suppliers or {})
	local activeSession = TelemetryAggregator.GetActiveSessionInfo(userId)
	local sessionSec = if activeSession then math.max(0, os.clock() - activeSession.JoinTime) else 0
	local plot = PlotService.GetPlotForUser(userId)

	-- Summarize Suppliers (only non-zero tiers)
	local supplierList: { { Tier: number, Name: string, Count: number } } = {}
	for tier = 1, SupplierConfig.MAX_TIER do
		local c = (profile.Suppliers and profile.Suppliers[tier]) or 0
		if c > 0 then
			local spec = SupplierConfig.Tiers[tier]
			table.insert(supplierList, {
				Tier = tier,
				Name = if spec then spec.Name else ("Tier " .. tostring(tier)),
				Count = c,
			})
		end
	end

	-- Summarize Staff by Role
	local staffSummary: { [string]: { HighestTier: number, TotalUnits: number, Breakdown: string } } = {}
	for _, role in ipairs({ "Cook", "Server", "Manager", "Performer" }) do
		local arr = if profile.Staff then profile.Staff[role] else nil
		local highest = StaffConfig.GetHighestRoleTier(arr or {})
		local total = 0
		local parts: { string } = {}
		if arr then
			for t = 1, StaffConfig.MAX_TIER do
				local c = arr[t] or 0
				if c > 0 then
					total += c
					table.insert(parts, string.format("Lv%d×%d", t, c))
				end
			end
		end
		staffSummary[role] = {
			HighestTier = highest,
			TotalUnits = total,
			Breakdown = if #parts > 0 then table.concat(parts, ", ") else "None",
		}
	end

	-- Summarize Top Dishes Served (FoodMastery)
	local topDishes: { { DishName: string, Servings: number } } = {}
	local totalMasteryServings = 0
	for dishId, servings in pairs(profile.FoodMastery or {}) do
		if type(servings) == "number" and servings > 0 then
			totalMasteryServings += servings
			local spec = FoodConfig.ById[dishId]
			table.insert(topDishes, {
				DishName = if spec then spec.Name else dishId,
				Servings = servings,
			})
		end
	end
	table.sort(topDishes, function(a, b)
		return a.Servings > b.Servings
	end)
	while #topDishes > 10 do
		table.remove(topDishes)
	end

	-- Discovered Pots count
	local potsDiscovered = 0
	for tier = 1, 5 do
		local dp = profile.DiscoveredPots
		if dp and (dp[tier] == true or dp[tostring(tier)] == true) then
			potsDiscovered += 1
		end
	end

	-- M7 Fix: GamepassesOwned is cleared in DataStore saves and verified live on join;
	-- for Offline users, query MarketplaceService if pass IDs are configured, else label clearly!
	local ownedPasses: { string } = {}
	if status == "Offline" then
		local MarketplaceService = game:GetService("MarketplaceService")
		local GamepassConfig = require(Shared.Config.GamepassConfig)
		local anyConfigured = false
		for _, pass in ipairs(GamepassConfig.Passes) do
			if pass.RobloxPassId > 0 then
				anyConfigured = true
				local okOwn, owns = pcall(function()
					return MarketplaceService:UserOwnsGamePassAsync(userId, pass.RobloxPassId)
				end)
				if okOwn and owns then
					table.insert(ownedPasses, pass.Key)
				end
			end
		end
		if not anyConfigured then
			table.insert(ownedPasses, "Not stored offline (checked live on join)")
		end
	else
		for k, owned in pairs(profile.GamepassesOwned or {}) do
			if owned then
				table.insert(ownedPasses, k)
			end
		end
	end
	table.sort(ownedPasses)

	-- Spawner purchase counts
	local spawnerBuys: { { PadId: string, Name: string, Count: number } } = {}
	for padId, cnt in pairs(profile.SpawnerPurchaseCounts or {}) do
		if type(cnt) == "number" and cnt > 0 then
			local spec = PadConfig.ById[padId]
			table.insert(spawnerBuys, {
				PadId = padId,
				Name = if spec then spec.DisplayName else padId,
				Count = cnt,
			})
		end
	end
	table.sort(spawnerBuys, function(a, b)
		return a.Count > b.Count
	end)

	return {
		UserId = userId,
		DisplayName = displayName,
		Username = username,
		Status = status, -- "Online" | "Offline"
		PlotIndex = if plot then plot.PlotIndex else nil,

		-- Playtime & Sessions
		SessionSec = math.floor(sessionSec),
		PlaytimeTodaySec = math.floor(profile.PlaytimeTodaySec or 0),
		TotalPlaytimeSec = math.floor(profile.TotalPlaytimeSec or 0),
		SessionsCount = math.floor(profile.SessionsCount or 0),
		FirstJoinUnix = profile.FirstJoinUnix or 0,
		LastLogoutUnix = profile.LastLogoutUnix or 0,

		-- Economy & Service
		Cash = math.floor(profile.Cash or 0),
		LifetimeCashEarned = math.floor(profile.LifetimeCashEarned or 0),
		PendingCashAtCashier = math.floor(profile.PendingCashAtCashier or 0),
		RollingCashPerMin = math.floor(profile.RollingCashPerMin or 0),
		SuppliesInKitchen = math.floor(profile.SuppliesInKitchen or 0),
		TotalCustomersServed = math.floor(profile.TotalCustomersServed or 0),
		TotalDishesServed = math.floor(profile.TotalDishesServed or totalMasteryServings),
		StarRating = profile.StarRating or 3.0,
		StarXP = math.floor(profile.StarXP or 0),
		ReviewCount = math.floor(profile.ReviewCount or 0),
		ReviewsSubmitted = math.floor(profile.ReviewsSubmitted or 0),
		SpiceBestStreak = math.floor(profile.SpiceBestStreak or 0),

		-- Progression & Merges
		UniquePadsUnlocked = padsCount,
		TotalPadsAvailable = 46,
		HighestFloor = highestFloor,
		UnlockedPadsList = unlockedList,
		SpawnerBuys = spawnerBuys,
		TotalMerges = math.floor(profile.TotalMerges or 0),
		HighestSupplierTier = highestSupplier,
		Suppliers = supplierList,
		Staff = staffSummary,

		-- Food & Pots
		PotsDiscovered = potsDiscovered,
		TopDishes = topDishes,

		-- Tutorial, Monetization, A/B & Activities
		TutorialCompleted = profile.TutorialCompleted == true,
		TutorialStep = profile.TutorialStep or 1,
		GamepassesOwned = ownedPasses,
		Experiments = table.clone(profile.Experiments or {}),
		ActivityCounts = table.clone(profile.ActivityCounts or {}),
	}
end

function AdminAnalyticsService.BuildServerOverview(): { [string]: any }
	local livePlayers: { { [string]: any } } = {}
	local totalPlaytimeSec = 0
	local totalSessionSec = 0
	local totalCash = 0
	local totalCashPerMin = 0
	local totalCustomers = 0
	local totalDishes = 0
	local totalPads = 0
	local totalMerges = 0
	local tutorialDoneCount = 0
	local floorCounts = { F1 = 0, F2 = 0, F3 = 0 }

	for _, p in ipairs(Players:GetPlayers()) do
		local prof = DataService.GetProfile(p.UserId)
		if prof then
			local padsCount, highestFloor = computeProfileProgress(prof)
			local highestSupplier = SupplierConfig.GetHighestTier(prof.Suppliers or {})
			local activeSession = TelemetryAggregator.GetActiveSessionInfo(p.UserId)
			local sessSec = if activeSession then math.max(0, os.clock() - activeSession.JoinTime) else 0
			local plot = PlotService.GetPlotForUser(p.UserId)

			local playSec = prof.TotalPlaytimeSec or 0
			local cust = prof.TotalCustomersServed or 0
			local dishes = prof.TotalDishesServed or 0
			local merges = prof.TotalMerges or 0

			totalPlaytimeSec += playSec
			totalSessionSec += sessSec
			totalCash += prof.Cash or 0
			totalCashPerMin += prof.RollingCashPerMin or 0
			totalCustomers += cust
			totalDishes += dishes
			totalPads += padsCount
			totalMerges += merges
			if prof.TutorialCompleted then
				tutorialDoneCount += 1
			end
			if highestFloor >= 3 then
				floorCounts.F3 += 1
			elseif highestFloor == 2 then
				floorCounts.F2 += 1
			else
				floorCounts.F1 += 1
			end

			local exps = prof.Experiments or {}
			local l1 = exps["_ActiveL1"]
			local l2 = exps["_ActiveL2"]
			local cohortTag = string.format(
				"%s / %s",
				if l1 and exps[l1] then exps[l1] else "-",
				if l2 and exps[l2] then exps[l2] else "-"
			)

			table.insert(livePlayers, {
				UserId = p.UserId,
				DisplayName = p.DisplayName,
				Username = p.Name,
				PlotIndex = if plot then plot.PlotIndex else nil,
				SessionSec = math.floor(sessSec),
				PlaytimeTodaySec = math.floor(prof.PlaytimeTodaySec or 0),
				TotalPlaytimeSec = math.floor(playSec),
				Cash = math.floor(prof.Cash or 0),
				LifetimeCashEarned = math.floor(prof.LifetimeCashEarned or 0),
				RollingCashPerMin = math.floor(prof.RollingCashPerMin or 0),
				TotalCustomersServed = math.floor(cust),
				TotalDishesServed = math.floor(dishes),
				UniquePadsUnlocked = padsCount,
				HighestFloor = highestFloor,
				TotalMerges = math.floor(merges),
				HighestSupplierTier = highestSupplier,
				StarRating = prof.StarRating or 3.0,
				TutorialCompleted = prof.TutorialCompleted == true,
				CohortTag = cohortTag,
			})
		end
	end

	table.sort(livePlayers, function(a, b)
		return a.Cash > b.Cash
	end)

	local n = #livePlayers
	local denom = math.max(1, n)

	return {
		ServerUptimeSec = math.floor(os.clock() - serverStartClock),
		PlayerCount = n,
		LiveSummary = {
			AvgPlaytimeMin = math.floor((totalPlaytimeSec / denom / 60) * 10 + 0.5) / 10,
			AvgSessionMin = math.floor((totalSessionSec / denom / 60) * 10 + 0.5) / 10,
			TotalPlaytimeMin = math.floor((totalPlaytimeSec / 60) * 10 + 0.5) / 10,
			AvgCash = math.floor(totalCash / denom),
			TotalCash = math.floor(totalCash),
			AvgCashPerMin = math.floor(totalCashPerMin / denom),
			TotalCustomersServed = math.floor(totalCustomers),
			AvgCustomersPerUser = math.floor(totalCustomers / denom),
			TotalDishesServed = math.floor(totalDishes),
			AvgPadsUnlocked = math.floor((totalPads / denom) * 10 + 0.5) / 10,
			TotalMerges = math.floor(totalMerges),
			TutorialCompletedPct = if n > 0 then math.floor((tutorialDoneCount / n) * 100 + 0.5) else 0,
			FloorCounts = floorCounts,
		},
		LivePlayers = livePlayers,
	}
end

function AdminAnalyticsService.InspectUserByQuery(query: any): { [string]: any }
	local targetUserId: number? = nil
	local resolvedName = ""
	local resolvedDisplay = ""

	if type(query) == "number" and query == query and query > 0 then
		targetUserId = math.floor(query)
	elseif type(query) == "string" then
		local trimmed = string.match(query, "^%s*(.-)%s*$") or ""
		if trimmed == "" then
			return { Ok = false, Error = "Enter a Roblox UserId or Username." }
		end
		local asNum = tonumber(trimmed)
		if asNum and asNum > 0 then
			targetUserId = math.floor(asNum)
		else
			-- Low Fix: Match exact Roblox Username first (never let an online DisplayName impostor shadow a real username!)
			local lower = string.lower(trimmed)
			for _, p in ipairs(Players:GetPlayers()) do
				if string.lower(p.Name) == lower then
					targetUserId = p.UserId
					resolvedName = p.Name
					resolvedDisplay = p.DisplayName
					break
				end
			end
			-- Next resolve official Roblox username via Players:GetUserIdFromNameAsync
			if not targetUserId then
				local ok, uid = pcall(function()
					return Players:GetUserIdFromNameAsync(trimmed)
				end)
				if ok and type(uid) == "number" and uid > 0 then
					targetUserId = uid
					resolvedName = trimmed
				end
			end
			-- Last resort: match online DisplayName if no official username matched
			if not targetUserId then
				for _, p in ipairs(Players:GetPlayers()) do
					if string.lower(p.DisplayName) == lower then
						targetUserId = p.UserId
						resolvedName = p.Name
						resolvedDisplay = p.DisplayName
						break
					end
				end
			end
			if not targetUserId then
				return { Ok = false, Error = "User not found: " .. trimmed }
			end
		end
	else
		return { Ok = false, Error = "Invalid search query." }
	end

	local uid = targetUserId :: number
	local onlinePlayer = Players:GetPlayerByUserId(uid)
	if onlinePlayer then
		resolvedName = onlinePlayer.Name
		resolvedDisplay = onlinePlayer.DisplayName
	elseif resolvedName == "" then
		local ok, name = pcall(function()
			return Players:GetNameFromUserIdAsync(uid)
		end)
		if ok and type(name) == "string" then
			resolvedName = name
		else
			resolvedName = "User_" .. tostring(uid)
		end
	end
	if resolvedDisplay == "" then
		resolvedDisplay = resolvedName
	end

	local ok, profile, status = DataService.InspectUserReadOnly(uid)
	if not ok or not profile then
		return {
			Ok = false,
			UserId = uid,
			Username = resolvedName,
			Error = if status == "NoSaveFound"
				then string.format("No saved restaurant found in DataStore for %s (%d).", resolvedName, uid)
				else string.format("Lookup failed (%s) for %s (%d).", tostring(status), resolvedName, uid),
		}
	end

	return {
		Ok = true,
		Data = summarizeProfileDetailed(uid, resolvedDisplay, resolvedName, status, profile),
	}
end

function AdminAnalyticsService.Init()
	Remotes.GetFunction(Remotes.Functions.AdminGetOverview).OnServerInvoke = function(player: Player)
		if not AdminAnalyticsService.IsAdmin(player) then
			return nil
		end
		return AdminAnalyticsService.BuildServerOverview()
	end

	Remotes.GetFunction(Remotes.Functions.AdminGetFunnelStats).OnServerInvoke = function(player: Player)
		if not AdminAnalyticsService.IsAdmin(player) then
			return nil
		end
		return TelemetryAggregator.BuildLiveAllExperimentsReport()
	end

	Remotes.GetFunction(Remotes.Functions.AdminInspectUser).OnServerInvoke = function(player: Player, query: any)
		if not AdminAnalyticsService.IsAdmin(player) then
			return nil
		end
		local now = os.clock()
		if (now - (lastLookupByAdmin[player.UserId] or 0)) < LOOKUP_COOLDOWN_SEC then
			return { Ok = false, Error = "Please wait 1 second between DataStore lookups." }
		end
		lastLookupByAdmin[player.UserId] = now
		return AdminAnalyticsService.InspectUserByQuery(query)
	end
end

function AdminAnalyticsService.CleanupPlayer(userId: number)
	lastLookupByAdmin[userId] = nil
end

return AdminAnalyticsService
