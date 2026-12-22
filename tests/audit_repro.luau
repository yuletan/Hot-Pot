-- Audit reproductions: runs the REAL server modules against a minimal Roblox mock.
-- Usage (repo root):  lune run tests/audit_repro.luau
-- Every "BUG" line shows current behaviour; after a fix it should print "ok".

local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local clock, epoch = 1000, 1800000000
local fakeOs = { clock = function() return clock end, time = function() return math.floor(epoch + clock) end, date = os.date }

local store = {} -- shared DataStore, seen by every mock server

local function copy(v)
	if type(v) ~= "table" then return v end
	local t = {}
	for k, x in v do t[k] = copy(x) end
	return t
end

local function signal()
	local handlers = {}
	return {
		Connect = function(_, fn) table.insert(handlers, fn) end,
		Fire = function(_, ...) for _, fn in handlers do fn(...) end end,
	}
end

local function newServer(jobId: string)
	local cache, events, sent, players = {}, {}, {}, {}

	local function node(path)
		return setmetatable({ __path = path }, {
			__index = function(_, key)
				if key == "WaitForChild" then return function(_, name) return node(path == "" and name or path .. "/" .. name) end end
				if key == "Parent" then return node(path:match("^(.*)/[^/]+$") or "") end
				return node(path == "" and key or path .. "/" .. key)
			end,
		})
	end

	local remotes = { Events = setmetatable({}, { __index = function(_, k) return k end }),
		Functions = setmetatable({}, { __index = function(_, k) return k end }) }
	function remotes.GetEvent(name)
		if not events[name] then
			local ev = { OnServerEvent = signal() }
			function ev.FireClient(_, plr, payload) table.insert(sent, { name, plr, payload }) end
			function ev.FireAllClients(_, payload) table.insert(sent, { name, nil, payload }) end
			events[name] = ev
		end
		return events[name]
	end
	remotes.GetFunction = remotes.GetEvent

	local dataStore = {}
	function dataStore.UpdateAsync(_, key, fn)
		local result = fn(copy(store[key]))
		if result ~= nil then store[key] = copy(result) end
		return copy(result)
	end

	local services = {
		Players = {
			PlayerAdded = signal(), PlayerRemoving = signal(),
			GetPlayers = function() local l = {} for _, p in players do table.insert(l, p) end return l end,
			GetPlayerByUserId = function(_, id) return players[id] end,
		},
		ReplicatedStorage = node(""),
		DataStoreService = { GetDataStore = function() return dataStore end },
		RunService = { IsStudio = function() return false end, Heartbeat = signal() },
		AnalyticsService = setmetatable({}, { __index = function() return function() end end }),
		MarketplaceService = { PromptGamePassPurchaseFinished = signal(), UserOwnsGamePassAsync = function() return false end },
		HttpService = {},
		Workspace = { FindFirstChild = function() return nil end },
	}

	-- Instances only need to be inert containers here
	local function inert()
		local self = { attrs = {}, Size = roblox.Vector3.new(1, 1, 1) }
		self.FindFirstChild = function() return nil end
		self.SetAttribute = function(_, k, v) self.attrs[k] = v end
		self.Destroy = function() end
		return self
	end

	local env
	local function load(path)
		if path:match("Remotes$") then return remotes end
		if not cache[path] then
			local file = "src/" .. path:gsub("^Shared", "shared") .. ".luau"
			local fnEnv = table.clone(env) -- lune copies keys, so no metatable tricks
			fnEnv.script = node(path)
			cache[path] = luau.load(fs.readFile(file), { debugName = file, environment = fnEnv, injectGlobals = true })()
		end
		return cache[path]
	end

	env = {
		game = { JobId = jobId, GetService = function(_, n) return services[n] or inert() end, BindToClose = function() end },
		require = function(n) return load((n.__path:gsub("^script/", "server/"))) end,
		os = fakeOs,
		task = { spawn = function(fn, ...) if fn == nil then return end end, defer = function(fn) fn() end,
			wait = function() end, delay = function() end },
		warn = function() end,
		Instance = { new = inert },
		Vector3 = roblox.Vector3, CFrame = roblox.CFrame, Color3 = roblox.Color3,
		UDim2 = roblox.UDim2, UDim = roblox.UDim, Enum = roblox.Enum,
	}

	local S = { sent = sent }
	for _, name in { "DataService", "PlotService", "TycoonPadService", "SupplyChainService", "DiningService",
		"PerkActivityService", "MonetizationService", "CustomerModeService" } do
		S[name] = load("server/Services/" .. name)
		S[name].Init()
	end
	S.PadConfig = load("Shared/Config/PadConfig")

	function S.join(id: number)
		local p = { UserId = id, DisplayName = "P" .. id, CharacterAdded = signal(), SetAttribute = function() end }
		players[id] = p
		local profile = S.DataService.LoadPlayer(p)
		S.PlotService.AssignPlot(p)
		return p, profile
	end
	function S.leave(p)
		for _, n in { "CustomerModeService", "PerkActivityService", "DiningService", "SupplyChainService", "TycoonPadService" } do
			S[n].CleanupPlayer(p.UserId)
		end
		S.PlotService.ReleasePlot(p.UserId)
		S.DataService.ReleasePlayer(p)
		players[p.UserId] = nil
	end
	function S.fire(name, p, ...) remotes.GetEvent(name).OnServerEvent:Fire(p, ...) end
	function S.tick(p, seconds)
		for _ = 1, math.floor(seconds * 4) do
			clock += 0.25
			S.SupplyChainService.TickPlayer(p, 0.25)
			S.DiningService.TickPlayer(p, 0.25)
		end
	end
	return S
end

local function report(bug: boolean, title: string, detail: string)
	print(string.format("%s  %s\n      %s", bug and "BUG" or "ok ", title, detail))
end

math.randomseed(1)

do -- 1. Rejoin before the old server has released its lock
	store = {}
	local A, B = newServer("server-A"), newServer("server-B")
	local pa, prof = A.join(1)
	prof.Cash = 5000000
	prof.UnlockedPads.z2_mezzanine_unlock = true
	A.DataService.SavePlayer(1, false) -- autosave; lock is held by A
	clock += 2
	local pb, profB = B.join(1) -- B loads while A still holds the lock
	local loadedByB = profB.Cash
	A.leave(pa) -- A's final save lands and releases the lock
	clock += 180
	B.leave(pb)
	local saved = store.User_1.Profile
	report(saved.Cash < 5000000, "Fast rejoin wipes the save",
		string.format("B loaded $%d instead of $5000000; stored cash afterwards: $%d, mezzanine: %s",
			loadedByB, saved.Cash, tostring(saved.UnlockedPads.z2_mezzanine_unlock)))
end

do -- 2. Client decides whether a dip was "Perfect"
	store = {}
	local S = newServer("s")
	local p, prof = S.join(2)
	S.fire("RequestEnterCustomerMode", p, S.PlotService.GetPlotForUser(2).PlotIndex) -- own plot
	local start = prof.Cash
	for i = 1, 2400 do -- one hour at the 1.5 s limit
		clock += 1.6
		S.fire("RequestCustomerDipResult", p, "Perfect")
		if i % 3 == 0 then S.fire("RequestCustomerCoolDown", p, "IceJelly") end
	end
	report(prof.Cash - start > 1e6, "Forged 'Perfect' dips on your own plot print money",
		string.format("+$%d in ~1 h, best streak %d", prof.Cash - start, prof.SpiceBestStreak))
end

do -- 3. NaN star rating sent by a visitor
	store = {}
	local S = newServer("s")
	local host, hostProf = S.join(3)
	local visitor = S.join(4)
	S.fire("RequestEnterCustomerMode", visitor, S.PlotService.GetPlotForUser(3).PlotIndex)
	S.fire("RequestSubmitPeerReview", visitor, 0 / 0)
	local r = hostProf.StarRating
	report(r ~= r, "A visitor can corrupt the host's saved rating with NaN",
		"host StarRating=" .. tostring(r) .. ", ReviewScoreSum=" .. tostring(hostProf.ReviewScoreSum))
end

do -- 4. Spawner price lives only in server memory
	store = {}
	local S = newServer("s")
	local p, prof = S.join(5)
	prof.UnlockedPads.z1a_starter_hall = true
	prof.Experiments["EXP-02_TutorialMode"] = "EXP02_A"
	prof.Experiments["EXP-03_EarlyMergeCost"] = "EXP03_A"
	prof.Cash = 1e9
	local function hire()
		clock += 1
		local before = S.DataService.GetProfile(5).Cash
		S.TycoonPadService.HandleStepPad(p, "z1a_hire_supplier_lv1")
		return before - S.DataService.GetProfile(5).Cash
	end
	local first, last = hire(), 0
	for _ = 1, 19 do last = hire() end
	S.leave(p)
	p = S.join(5)
	local after = hire()
	report(after == first, "Rejoining resets spawner prices",
		string.format("1st hire $%d, 20th $%d, first after rejoin $%d", first, last, after))
end

do -- 5. Activities with no client UI still pay
	store = {}
	local S = newServer("s")
	local p, prof = S.join(6)
	local start = prof.Cash
	for _ = 1, 100 do
		clock += 12.1
		S.fire("RequestCompleteNoodleQTE", p, 1)
	end
	report(prof.Cash > start, "Noodle QTE pays with no QTE, pad or position check",
		string.format("+$%d from 100 bare remote calls on a brand-new profile", prof.Cash - start))
end

do -- 6. EXP-01 "slow" hauler
	store = {}
	local S = newServer("s")
	local p, prof = S.join(7)
	prof.Experiments["EXP-01_SupplyPickup"] = "EXP01_B"
	prof.Experiments["EXP-02_TutorialMode"] = "EXP02_A"
	prof.Suppliers = { [1] = 1 }
	prof.SuppliesInKitchen = 0
	for _ = 1, 240 do S.SupplyChainService.TickPlayer(p, 0.25) end
	local share = prof.SuppliesInKitchen / (10 / 6 * 60)
	report(share > 0.5, "EXP-01 hauler is meant to run at 20% speed",
		string.format("it delivered %.0f%% of one Walker's output", share * 100))
end

do -- 7. Offline bank input vs. real income
	store = {}
	local S = newServer("s")
	local p, prof = S.join(8)
	for _, pad in S.PadConfig.Pads do
		if pad.Kind == "Table" and pad.Id:match("^z1") then prof.UnlockedPads[pad.Id] = true end
	end
	prof.GamepassesOwned.AutoCollect = true
	S.tick(p, 120)
	local start, sum, n = prof.Cash, 0, 0
	for _ = 1, 600 do
		S.tick(p, 1)
		sum += prof.RollingCashPerMin
		n += 1
	end
	local real, estimate = (prof.Cash - start) / 10, sum / n
	report(real > estimate * 2, "Offline bank is based on one table's income, not the restaurant's",
		string.format("real $%.0f/min vs RollingCashPerMin $%.0f/min (%.1fx)", real, estimate, real / estimate))
end

do -- 8. Purchases create gaps in saved number-keyed tables
	store = {}
	local S = newServer("s")
	local p, prof = S.join(9)
	prof.UnlockedPads.z1b_intake_conveyor = true
	prof.Cash = 1e6
	prof.Experiments["EXP-02_TutorialMode"] = "EXP02_A"
	S.TycoonPadService.HandleStepPad(p, "z1b_hire_supplier_lv4")
	local keys = {}
	for k in prof.Suppliers do table.insert(keys, k) end
	table.sort(keys)
	report(keys[#keys] > #keys, "Suppliers table has gaps (Roblox cannot save these reliably)",
		"tier keys: " .. table.concat(keys, ", "))
end
