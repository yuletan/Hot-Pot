--!strict
-- Server-Authoritative Session-Locked DataStore Service (TRAP 4 Compliant)
-- Uses single static key `User_{UserId}` with UpdateAsync session locking, exponential backoff,
-- strict loadSucceeded guard (NEVER saves a failed load), 180s auto-save, and BindToClose 30s budget.
-- Note: Studio testing requires "Enable Studio Access to API Services" on a separate test place.

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local EconomyConfig = require(Shared.Config.EconomyConfig)
local ExperimentConfig = require(Shared.Config.ExperimentConfig)
local ProfileTypes = require(Shared.Types.ProfileTypes)
local Remotes = require(Shared.Net.Remotes)

type PlayerProfile = ProfileTypes.PlayerProfile
type OfflineSummary = ProfileTypes.OfflineSummary

local STORE_NAME = "ImperialHotPotTycoon_v1"
local SCHEMA_VERSION = 1
local AUTO_SAVE_INTERVAL_SEC = 180
local SESSION_LOCK_STALE_SEC = 300
local MAX_RETRIES = 4

local DataService = {}

local dataStore: DataStore? = nil
local profiles: { [number]: PlayerProfile } = {}
local loadSucceeded: { [number]: boolean } = {}
local pendingOfflineBank: { [number]: OfflineSummary } = {}
local sessionId = string.format("%s_%d", game.JobId ~= "" and game.JobId or "Studio", os.time())

local function deepCopy(tbl: any): any
	if type(tbl) ~= "table" then
		return tbl
	end
	local copy = {}
	for k, v in pairs(tbl) do
		copy[k] = deepCopy(v)
	end
	return copy
end

function DataService.CreateDefaultProfile(userId: number): PlayerProfile
	local experiments = ExperimentConfig.EnsureAllAssignments(userId, nil)
	local startSuppliers: { [number]: number } = { [1] = 1 } -- TRAP 9: Free starter Lv 1 Walker always active
	-- EXP-02 Variant B (SuperSimple): Start with 4 Walkers ready for instant $0 5th -> 5->1 merge!
	if experiments["EXP-02_TutorialMode"] == "EXP02_B" then
		startSuppliers[1] = 4
	end

	return {
		SchemaVersion = SCHEMA_VERSION,
		Cash = EconomyConfig.STARTING_CASH,
		SuppliesInKitchen = EconomyConfig.STARTING_SUPPLIES,
		PendingCashAtCashier = 0,
		StarRating = 3.0,
		StarXP = 0,
		LastLogoutUnix = os.time(),
		RollingCashPerMin = 60,
		Experiments = experiments,
		TutorialCompleted = false,
		TutorialStep = 1,
		UnlockedPads = {},
		Suppliers = startSuppliers,
		Staff = {
			Server = { [1] = 1 },
			Cook = { [1] = 1 },
			Manager = {},
			Performer = {},
		},
		FoodMastery = {},
		DiscoveredPots = { [1] = true },
		SpiceBestStreak = 0,
		ReviewsSubmitted = 0,
		ReviewScoreSum = 0,
		ReviewCount = 0,
		Zone1BFirstMergesCount = 0,
		GamepassesOwned = {},
		Settings = {
			MusicVolume = 0.40,
			SFXVolume = 0.80,
			LowFXMode = false,
		},
	}
end

local function reconcileProfile(userId: number, loaded: any): PlayerProfile
	local defaults = DataService.CreateDefaultProfile(userId)
	if type(loaded) ~= "table" then
		return defaults
	end
	for k, v in pairs(defaults) do
		if loaded[k] == nil then
			loaded[k] = deepCopy(v)
		end
	end
	loaded.Experiments = ExperimentConfig.EnsureAllAssignments(userId, loaded.Experiments)
	if type(loaded.Staff) ~= "table" then
		loaded.Staff = defaults.Staff
	else
		for _, role in ipairs({ "Server", "Cook", "Manager", "Performer" }) do
			if type(loaded.Staff[role]) ~= "table" then
				loaded.Staff[role] = {}
			end
		end
	end
	if type(loaded.Suppliers) ~= "table" then
		loaded.Suppliers = { [1] = 1 }
	end
	-- Guarantee starter Lv 1 Walker floor (TRAP 9)
	local anySupplier = false
	for _, cnt in pairs(loaded.Suppliers) do
		if cnt > 0 then
			anySupplier = true
			break
		end
	end
	if not anySupplier then
		loaded.Suppliers[1] = 1
	end
	loaded.SchemaVersion = SCHEMA_VERSION
	return loaded :: PlayerProfile
end

local function retryPcall(fn: () -> any): (boolean, any)
	local lastErr: any = nil
	for attempt = 1, MAX_RETRIES do
		local ok, res = pcall(fn)
		if ok then
			return true, res
		end
		lastErr = res
		task.wait(0.5 * (2 ^ (attempt - 1)))
	end
	return false, lastErr
end

function DataService.Init()
	local ok, store = pcall(function()
		return DataStoreService:GetDataStore(STORE_NAME)
	end)
	if ok then
		dataStore = store
	else
		warn("[DataService] DataStore unavailable (Studio API Access disabled?); running in memory-only fallback:", store)
	end

	-- Claim Offline Cash Bank Remote (100% server-authoritative)
	local claimEv = Remotes.GetEvent(Remotes.Events.RequestClaimOfflineBank)
	claimEv.OnServerEvent:Connect(function(player: Player)
		local summary = pendingOfflineBank[player.UserId]
		local profile = profiles[player.UserId]
		if not summary or not profile or summary.EarnedCash <= 0 then
			return
		end
		pendingOfflineBank[player.UserId] = nil
		profile.Cash += summary.EarnedCash
		DataService.SyncProfile(player)
	end)

	-- Update Client Settings Remote (validated bounds)
	local settingsEv = Remotes.GetEvent(Remotes.Events.RequestUpdateSettings)
	settingsEv.OnServerEvent:Connect(function(player: Player, newSettings: any)
		local profile = profiles[player.UserId]
		if not profile or type(newSettings) ~= "table" then
			return
		end
		if type(newSettings.MusicVolume) == "number" then
			profile.Settings.MusicVolume = math.clamp(newSettings.MusicVolume, 0, 1)
		end
		if type(newSettings.SFXVolume) == "number" then
			profile.Settings.SFXVolume = math.clamp(newSettings.SFXVolume, 0, 1)
		end
		if type(newSettings.LowFXMode) == "boolean" then
			profile.Settings.LowFXMode = newSettings.LowFXMode
		end
		DataService.SyncProfile(player)
	end)

	-- Periodic Auto-Save Loop (~180s)
	task.spawn(function()
		while true do
			task.wait(AUTO_SAVE_INTERVAL_SEC)
			for _, player in ipairs(Players:GetPlayers()) do
				DataService.SavePlayer(player.UserId, false)
			end
		end
	end)

	-- Graceful BindToClose respecting ~30s shutdown budget (TRAP 4)
	game:BindToClose(function()
		local startClock = os.clock()
		local remaining = 0
		for _, player in ipairs(Players:GetPlayers()) do
			remaining += 1
			task.spawn(function()
				DataService.SavePlayer(player.UserId, true)
				remaining -= 1
			end)
		end
		while remaining > 0 and (os.clock() - startClock) < 25 do
			task.wait(0.1)
		end
	end)
end

function DataService.LoadPlayer(player: Player): PlayerProfile
	local userId = player.UserId
	local key = string.format("User_%d", userId)

	if not dataStore then
		local fallback = DataService.CreateDefaultProfile(userId)
		profiles[userId] = fallback
		loadSucceeded[userId] = false -- Never write fallback to DataStore
		return fallback
	end

	local loadedData: any = nil
	local ok, err = retryPcall(function()
		return (dataStore :: DataStore):UpdateAsync(key, function(oldRecord: any)
			local now = os.time()
			if type(oldRecord) == "table" and type(oldRecord._Lock) == "table" then
				local lockAge = now - (oldRecord._Lock.Time or 0)
				if oldRecord._Lock.SessionId ~= sessionId and lockAge < SESSION_LOCK_STALE_SEC then
					-- Active session lock elsewhere; steal only after stale timeout
					return nil
				end
			end
			local record = if type(oldRecord) == "table" then oldRecord else {}
			record._Lock = { SessionId = sessionId, Time = now }
			loadedData = record.Profile
			return record
		end)
	end)

	if not ok then
		warn(string.format("[DataService] Load failed for User_%d: %s (saving disabled for this session!)", userId, tostring(err)))
		local safeProfile = DataService.CreateDefaultProfile(userId)
		profiles[userId] = safeProfile
		loadSucceeded[userId] = false -- TRAP 4: NEVER save a player whose initial load failed
		return safeProfile
	end

	local profile = reconcileProfile(userId, loadedData)
	profiles[userId] = profile
	loadSucceeded[userId] = true

	-- Compute Offline Cash Bank if player was away >= 120s
	local now = os.time()
	local awaySec = math.max(0, now - (profile.LastLogoutUnix or now))
	local rateMult, capHours = ExperimentConfig.GetOfflineParams(profile.Experiments)
	local hasVIP = profile.GamepassesOwned["VIP"] == true
	local earned = EconomyConfig.ComputeOfflineEarnings(awaySec, profile.RollingCashPerMin, rateMult, capHours, hasVIP)
	if earned > 0 then
		local summary: OfflineSummary = {
			AwaySeconds = awaySec,
			EarnedCash = earned,
			RateMultiplier = rateMult,
			CapHours = capHours + (if hasVIP then EconomyConfig.OFFLINE_VIP_BONUS_HOURS else 0),
		}
		pendingOfflineBank[userId] = summary
		task.defer(function()
			Remotes.GetEvent(Remotes.Events.OfflineBankReady):FireClient(player, summary)
		end)
	end

	return profile
end

function DataService.SavePlayer(userId: number, releaseLock: boolean): boolean
	-- TRAP 4: NEVER save if initial load failed!
	if not loadSucceeded[userId] or not dataStore then
		return false
	end
	local profile = profiles[userId]
	if not profile then
		return false
	end

	profile.LastLogoutUnix = os.time()
	local snapshot = deepCopy(profile)
	local key = string.format("User_%d", userId)

	local ok, err = retryPcall(function()
		return (dataStore :: DataStore):UpdateAsync(key, function(oldRecord: any)
			local record = if type(oldRecord) == "table" then oldRecord else {}
			if type(record._Lock) == "table" and record._Lock.SessionId ~= sessionId then
				-- Another server legitimately holds the lock; abort overwrite
				return nil
			end
			record.Profile = snapshot
			record._Lock = if releaseLock then nil else { SessionId = sessionId, Time = os.time() }
			return record
		end)
	end)

	if not ok and not RunService:IsStudio() then
		warn(string.format("[DataService] Save failed for User_%d: %s", userId, tostring(err)))
	end
	return ok
end

function DataService.ReleasePlayer(player: Player)
	local userId = player.UserId
	DataService.SavePlayer(userId, true)
	profiles[userId] = nil
	loadSucceeded[userId] = nil
	pendingOfflineBank[userId] = nil
end

function DataService.GetProfile(userId: number): PlayerProfile?
	return profiles[userId]
end

function DataService.GetPendingOffline(userId: number): OfflineSummary?
	return pendingOfflineBank[userId]
end

function DataService.SyncProfile(player: Player)
	local profile = profiles[player.UserId]
	if profile then
		Remotes.GetEvent(Remotes.Events.ProfileSync):FireClient(player, profile)
	end
end

return DataService
