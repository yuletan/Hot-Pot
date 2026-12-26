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
local SupplierConfig = require(Shared.Config.SupplierConfig)
local StaffConfig = require(Shared.Config.StaffConfig)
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
local inFlightSaves = 0
local sessionId = string.format("%s_%d", game.JobId ~= "" and game.JobId or "Studio", os.time())

local function isFiniteNumber(v: any): boolean
	return type(v) == "number" and v == v and v ~= math.huge and v ~= -math.huge
end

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

-- C2 Fix: Dense contiguous 1..N arrays with zero gaps so Roblox DataStore serializes them reliably
local function createDenseTierArray(maxTier: number, initial: { [number]: number }?): { [number]: number }
	local arr: { [number]: number } = table.create(maxTier, 0)
	if initial then
		for tier = 1, maxTier do
			local val = initial[tier]
			arr[tier] = if isFiniteNumber(val) and val > 0 then math.floor(val) else 0
		end
	end
	return arr
end

local function createDensePotArray(initial: { [number]: boolean }?): { [number]: boolean }
	local arr: { [number]: boolean } = table.create(5, false)
	arr[1] = true
	if initial then
		for tier = 1, 5 do
			if initial[tier] == true then
				arr[tier] = true
			end
		end
	end
	return arr
end

function DataService.CreateDefaultProfile(userId: number): PlayerProfile
	local experiments = ExperimentConfig.EnsureAllAssignments(userId, nil)
	local startSuppliers = createDenseTierArray(SupplierConfig.MAX_TIER, { [1] = 1 }) -- TRAP 9: Free starter Lv 1 Walker always active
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
			Server = createDenseTierArray(StaffConfig.MAX_TIER, { [1] = 1 }),
			Cook = createDenseTierArray(StaffConfig.MAX_TIER, { [1] = 1 }),
			Manager = createDenseTierArray(StaffConfig.MAX_TIER, nil),
			Performer = createDenseTierArray(StaffConfig.MAX_TIER, nil),
		},
		FoodMastery = {},
		DiscoveredPots = createDensePotArray({ [1] = true }),
		SpiceBestStreak = 0,
		ReviewsSubmitted = 0,
		ReviewScoreSum = 0,
		ReviewCount = 0,
		Zone1BFirstMergesCount = 0,
		SpawnerPurchaseCounts = {},
		GamepassesOwned = {},
		PlaytimeDayKey = os.date("!%Y-%m-%d"),
		PlaytimeTodaySec = 0,
		TotalPlaytimeSec = 0,
		FirstJoinUnix = os.time(),
		SessionsCount = 0,
		TotalCustomersServed = 0,
		TotalDishesServed = 0,
		LifetimeCashEarned = EconomyConfig.STARTING_CASH,
		TotalMerges = 0,
		ActivityCounts = {},
		ClaimedPlaytimeRewards = {},
		ActiveTempBuffs = {},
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

	-- M6 Fix: Run legacy save migrations BEFORE filling missing keys from defaults!
	if loaded.TotalPlaytimeSec == nil then
		loaded.TotalPlaytimeSec = if isFiniteNumber(loaded.PlaytimeTodaySec) and loaded.PlaytimeTodaySec > 0 then loaded.PlaytimeTodaySec else 0
	end
	if loaded.LifetimeCashEarned == nil then
		local existingCash = if isFiniteNumber(loaded.Cash) and loaded.Cash > 0 then loaded.Cash else 0
		loaded.LifetimeCashEarned = math.max(EconomyConfig.STARTING_CASH, existingCash)
	end
	if loaded.TotalMerges == nil then
		loaded.TotalMerges = if isFiniteNumber(loaded.Zone1BFirstMergesCount) and loaded.Zone1BFirstMergesCount > 0 then loaded.Zone1BFirstMergesCount else 0
	end
	if loaded.FirstJoinUnix == nil then
		-- Legacy saves predate FirstJoinUnix: store 0 so Admin Inspector displays "N/A" rather than faking "today"
		loaded.FirstJoinUnix = 0
	end

	for k, v in pairs(defaults) do
		if loaded[k] == nil then
			loaded[k] = deepCopy(v)
		end
	end
	loaded.Experiments = ExperimentConfig.EnsureAllAssignments(userId, loaded.Experiments)

	-- C2 Fix: Enforce dense gapless arrays for Staff, Suppliers, and DiscoveredPots
	if type(loaded.Staff) ~= "table" then
		loaded.Staff = defaults.Staff
	else
		for _, role in ipairs({ "Server", "Cook", "Manager", "Performer" }) do
			loaded.Staff[role] = createDenseTierArray(StaffConfig.MAX_TIER, if type(loaded.Staff[role]) == "table" then loaded.Staff[role] else nil)
		end
	end
	loaded.Suppliers = createDenseTierArray(SupplierConfig.MAX_TIER, if type(loaded.Suppliers) == "table" then loaded.Suppliers else { [1] = 1 })
	loaded.DiscoveredPots = createDensePotArray(if type(loaded.DiscoveredPots) == "table" then loaded.DiscoveredPots else nil)

	if type(loaded.SpawnerPurchaseCounts) ~= "table" then
		loaded.SpawnerPurchaseCounts = {}
	end
	if type(loaded.ActivityCounts) ~= "table" then
		loaded.ActivityCounts = {}
	end
	if type(loaded.ClaimedPlaytimeRewards) ~= "table" then
		loaded.ClaimedPlaytimeRewards = {}
	end
	if type(loaded.ActiveTempBuffs) ~= "table" then
		loaded.ActiveTempBuffs = {}
	end
	if not isFiniteNumber(loaded.PlaytimeTodaySec) or loaded.PlaytimeTodaySec < 0 then
		loaded.PlaytimeTodaySec = 0
	end
	if not isFiniteNumber(loaded.TotalPlaytimeSec) or loaded.TotalPlaytimeSec < 0 then
		loaded.TotalPlaytimeSec = loaded.PlaytimeTodaySec
	end
	if not isFiniteNumber(loaded.FirstJoinUnix) or loaded.FirstJoinUnix < 0 then
		loaded.FirstJoinUnix = 0
	end
	if not isFiniteNumber(loaded.SessionsCount) or loaded.SessionsCount < 0 then
		loaded.SessionsCount = 0
	end
	if not isFiniteNumber(loaded.TotalCustomersServed) or loaded.TotalCustomersServed < 0 then
		loaded.TotalCustomersServed = 0
	end
	if not isFiniteNumber(loaded.TotalDishesServed) or loaded.TotalDishesServed < 0 then
		loaded.TotalDishesServed = 0
	end
	if not isFiniteNumber(loaded.LifetimeCashEarned) or loaded.LifetimeCashEarned < 0 then
		loaded.LifetimeCashEarned = math.max(EconomyConfig.STARTING_CASH, loaded.Cash or 0)
	end
	if not isFiniteNumber(loaded.TotalMerges) or loaded.TotalMerges < 0 then
		loaded.TotalMerges = loaded.Zone1BFirstMergesCount or 0
	end
	if type(loaded.PlaytimeDayKey) ~= "string" then
		loaded.PlaytimeDayKey = os.date("!%Y-%m-%d")
	end
	-- Guard StarRating / ReviewScoreSum against any legacy NaN
	if not isFiniteNumber(loaded.StarRating) then
		loaded.StarRating = 3.0
	end
	if not isFiniteNumber(loaded.ReviewScoreSum) then
		loaded.ReviewScoreSum = 0
	end
	if not isFiniteNumber(loaded.RollingCashPerMin) or loaded.RollingCashPerMin < 0 then
		loaded.RollingCashPerMin = 60
	end

	-- Guarantee starter Lv 1 Walker floor (TRAP 9)
	local anySupplier = false
	for tier = 1, SupplierConfig.MAX_TIER do
		if (loaded.Suppliers[tier] or 0) > 0 then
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

-- M7 Fix: Unified helper so every positive cash grant also updates LifetimeCashEarned
function DataService.GrantCash(profile: PlayerProfile, amount: number)
	if not isFiniteNumber(amount) or amount <= 0 then
		return
	end
	profile.Cash += amount
	profile.LifetimeCashEarned = (profile.LifetimeCashEarned or 0) + amount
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
		DataService.GrantCash(profile, summary.EarnedCash)
		DataService.SyncProfile(player)
	end)

	-- Update Client Settings Remote (C4 Fix: strictly reject NaN / Inf values)
	local settingsEv = Remotes.GetEvent(Remotes.Events.RequestUpdateSettings)
	settingsEv.OnServerEvent:Connect(function(player: Player, newSettings: any)
		local profile = profiles[player.UserId]
		if not profile or type(newSettings) ~= "table" then
			return
		end
		if isFiniteNumber(newSettings.MusicVolume) then
			profile.Settings.MusicVolume = math.clamp(newSettings.MusicVolume, 0, 1)
		end
		if isFiniteNumber(newSettings.SFXVolume) then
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

	-- Graceful BindToClose respecting ~30s shutdown budget AND waiting on in-flight leave saves (TRAP 4)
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
		while (remaining > 0 or inFlightSaves > 0) and (os.clock() - startClock) < 25 do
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

	-- C1 Fix: Explicitly verify lock acquisition! If another server holds a fresh lock,
	-- retry with backoff and NEVER mark loadSucceeded=true or overwrite the player's save.
	local loadedData: any = nil
	local lockAcquired = false
	local lastErr: any = nil

	for attempt = 1, MAX_RETRIES do
		lockAcquired = false
		local ok, res = pcall(function()
			return (dataStore :: DataStore):UpdateAsync(key, function(oldRecord: any)
				local now = os.time()
				if type(oldRecord) == "table" and type(oldRecord._Lock) == "table" then
					local lockAge = now - (oldRecord._Lock.Time or 0)
					if oldRecord._Lock.SessionId ~= sessionId and lockAge < SESSION_LOCK_STALE_SEC then
						-- Active session lock on another server; abort without claiming lock
						return nil
					end
				end
				local record = if type(oldRecord) == "table" then oldRecord else {}
				record._Lock = { SessionId = sessionId, Time = now }
				loadedData = record.Profile
				lockAcquired = true
				return record
			end)
		end)

		if ok and lockAcquired then
			break
		end
		lastErr = if not ok then res else "SessionLockedByAnotherServer"
		if attempt < MAX_RETRIES then
			task.wait(0.5 * (2 ^ (attempt - 1)))
		end
	end

	if not lockAcquired then
		local safeProfile = DataService.CreateDefaultProfile(userId)
		profiles[userId] = safeProfile
		loadSucceeded[userId] = false -- TRAP 4 / C1 Fix: NEVER overwrite DataStore when lock was not acquired!

		-- M10 Fix: In Roblox Studio when API Services are disabled, fall back to memory-only instead of kicking the dev!
		if RunService:IsStudio() and lastErr ~= "SessionLockedByAnotherServer" then
			warn(string.format("[DataService] Studio DataStore unavailable for User_%d (%s); running unsaved memory-only session.", userId, tostring(lastErr)))
			return safeProfile
		end

		warn(string.format("[DataService] Load blocked/failed for User_%d: %s (saving DISABLED to prevent wipe!)", userId, tostring(lastErr)))
		pcall(function()
			player:Kick("Your restaurant save is still finishing on a previous server. Please rejoin in a few seconds.")
		end)
		return safeProfile
	end

	-- H5 Fix (Patch P5): If the player disconnected while UpdateAsync was yielding, immediately release our lock and do NOT leak the profile!
	local leftDuringLoad = (typeof(player) == "Instance" and player.Parent == nil) or (Players:GetPlayerByUserId(userId) == nil)
	if leftDuringLoad then
		pcall(function()
			(dataStore :: DataStore):UpdateAsync(key, function(oldRecord: any)
				if type(oldRecord) == "table" and type(oldRecord._Lock) == "table" and oldRecord._Lock.SessionId == sessionId then
					oldRecord._Lock = nil
					return oldRecord
				end
				return nil
			end)
		end)
		return DataService.CreateDefaultProfile(userId)
	end

	local profile = reconcileProfile(userId, loadedData)
	profile.SessionsCount = (profile.SessionsCount or 0) + 1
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
	-- TRAP 4 / C1 Fix: NEVER save if initial load failed or lock was not acquired!
	if not loadSucceeded[userId] or not dataStore then
		return false
	end
	local profile = profiles[userId]
	if not profile then
		return false
	end

	inFlightSaves += 1
	profile.LastLogoutUnix = os.time()
	local snapshot = deepCopy(profile)
	-- Never persist GamepassesOwned as authoritative truth (MonetizationService verifies live via MarketplaceService)
	snapshot.GamepassesOwned = {}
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

	inFlightSaves = math.max(0, inFlightSaves - 1)
	if not ok and not RunService:IsStudio() then
		warn(string.format("[DataService] Save failed for User_%d: %s", userId, tostring(err)))
	end
	return ok
end

function DataService.ReleasePlayer(player: Player)
	local userId = player.UserId
	-- High #7 + M7 Fix: Auto-credit unclaimed Offline Bank earnings AND record in LifetimeCashEarned before final save
	local unclaimed = pendingOfflineBank[userId]
	local profile = profiles[userId]
	if unclaimed and profile and unclaimed.EarnedCash > 0 then
		DataService.GrantCash(profile, unclaimed.EarnedCash)
		pendingOfflineBank[userId] = nil
	end
	DataService.SavePlayer(userId, true)
	profiles[userId] = nil
	loadSucceeded[userId] = nil
	pendingOfflineBank[userId] = nil
end

function DataService.GetProfile(userId: number): PlayerProfile?
	return profiles[userId]
end

function DataService.GetAllLoadedProfiles(): { [number]: PlayerProfile }
	return profiles
end

-- Strictly READ-ONLY DataStore inspector for Admin Panel (NEVER touches _Lock or mutates saves!)
function DataService.InspectUserReadOnly(userId: number): (boolean, PlayerProfile?, string)
	if not isFiniteNumber(userId) or userId <= 0 then
		return false, nil, "InvalidUserId"
	end
	local uid = math.floor(userId)
	local live = profiles[uid]
	if live then
		return true, deepCopy(live) :: PlayerProfile, "Online"
	end
	if not dataStore then
		return false, nil, "DataStoreUnavailable"
	end
	local key = string.format("User_%d", uid)
	local ok, raw = pcall(function()
		return (dataStore :: DataStore):GetAsync(key)
	end)
	if not ok then
		return false, nil, "DataStoreError"
	end
	if type(raw) ~= "table" or type(raw.Profile) ~= "table" then
		return false, nil, "NoSaveFound"
	end
	local reconciled = reconcileProfile(uid, deepCopy(raw.Profile))
	return true, reconciled, "Offline"
end

function DataService.IsLoadSucceeded(userId: number): boolean
	return loadSucceeded[userId] == true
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
