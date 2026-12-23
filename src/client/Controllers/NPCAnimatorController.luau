--!strict
-- Client-Side Zero-Humanoid NPC, Staff Rig & Dynamic Table Service Animator (TRAP 2 Compliant!)
-- * Animates ambient night-market street pedestrians, peeling diners, Gold Lantern Express Elevator
--   0.5s shimmer teleports, 1-Leader + synced follower offsets for 8-12 seat Lazy Susan Banquets,
--   Batch D Staff Anchor Rigs + Rank Accessories, and live Batch C Pot + Hero Dish table swaps!
-- * Zero Roblox Humanoids or PathfindingService calls on either server or client!

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AssetCatalog = require(Shared.Config.AssetCatalog)
local PadConfig = require(Shared.Config.PadConfig)
local StaffConfig = require(Shared.Config.StaffConfig)
local Remotes = require(Shared.Net.Remotes)

type StreetWalker = {
	Root: Instance,
	IsModel: boolean,
	BaseY: number,
	LaneX: number,
	DirZ: number,
	PosZ: number,
	Speed: number,
	BobPhase: number,
}

type ShimmerAgent = {
	Part: BasePart,
	FromPos: Vector3,
	ToPos: Vector3,
	Elapsed: number,
	Duration: number,
	Followers: { { Part: BasePart, Offset: Vector3 } },
}

local NPCAnimatorController = {}

local npcFolder: Folder
local staffFolder: Folder
local serviceFolder: Folder
local streetWalkers: { StreetWalker } = {}
local activeTrips: { ShimmerAgent } = {}
local tableServiceByKey: { [string]: Folder } = {}
local lowFXMode = false
local isTouchOnly = UserInputService.TouchEnabled and (not UserInputService.KeyboardEnabled)
local lastStaffSignature = ""

local PLOT_LAYOUT = {
	[1] = { Side = -1, Pos = Vector3.new(-41, 0, -64) },
	[2] = { Side = -1, Pos = Vector3.new(-41, 0, 0) },
	[3] = { Side = -1, Pos = Vector3.new(-41, 0, 64) },
	[4] = { Side = 1, Pos = Vector3.new(41, 0, -64) },
	[5] = { Side = 1, Pos = Vector3.new(41, 0, 0) },
	[6] = { Side = 1, Pos = Vector3.new(41, 0, 64) },
}

local STAFF_STATIONS = {
	Cook = { Offset = Vector3.new(11.5, 0, 3.5), YawDeg = -90 },
	Server = { Offset = Vector3.new(-4.5, 0, 6.0), YawDeg = 0 },
	Manager = { Offset = Vector3.new(-11.5, 0, -8.5), YawDeg = -90 },
	Performer = { Offset = Vector3.new(-1.5, 1.2, 19.5), YawDeg = 180 },
}

local function currentLOD(): AssetCatalog.LODTier
	return AssetCatalog.GetPreferredLOD(lowFXMode, isTouchOnly)
end

local function plotOrigin(plotIndex: number): CFrame?
	local info = PLOT_LAYOUT[plotIndex]
	if not info then
		return nil
	end
	local yaw = if info.Side == 1 then 0 else math.pi
	return CFrame.new(info.Pos) * CFrame.Angles(0, yaw, 0)
end

local function cloneAssetOrFallback(assetId: string, cf: CFrame, parent: Instance): (Instance, boolean)
	local assetFolder = ReplicatedStorage:FindFirstChild("ModelAssets")
	local template = AssetCatalog.FindTemplate(assetFolder, assetId, currentLOD())
	if template and template:IsA("Model") then
		local clone = template:Clone()
		clone.Name = assetId
		for _, desc in ipairs(clone:GetDescendants()) do
			if desc:IsA("BasePart") then
				desc.Anchored = true
				desc.CanCollide = false
			end
		end
		clone:PivotTo(cf)
		clone.Parent = parent
		return clone, true
	end

	local entry = AssetCatalog.Get(assetId)
	local sz = if entry then Vector3.new(entry.SizeStuds[1], entry.SizeStuds[2], entry.SizeStuds[3]) else Vector3.new(2, 4, 2)
	local p = Instance.new("Part")
	p.Name = assetId
	p.Size = sz
	p.CFrame = cf * CFrame.new(0, sz.Y * 0.5, 0)
	p.Anchored = true
	p.CanCollide = false
	p.Material = Enum.Material.SmoothPlastic
	p.Color = if entry then Color3.fromHex(entry.FallbackColorHex) else Color3.fromHex("8B1E14")
	p.Parent = parent
	return p, false
end

local function makeDinerCapsule(color: Color3): Part
	local p = Instance.new("Part")
	p.Size = Vector3.new(1.5, 4.2, 1.5)
	p.Anchored = true
	p.CanCollide = false
	p.Material = Enum.Material.SmoothPlastic
	p.Color = color
	p.Parent = npcFolder
	return p
end

-- Spawns live Batch C rolled Hot Pot Vessel + Hero 3D Dish Platter on the active dining table
local function updateTableServiceVisual(plotIndex: number, tableId: string, potModel: string?, dishRarity: string?, dishId: string?)
	local key = tostring(plotIndex) .. "_" .. tableId
	local existing = tableServiceByKey[key]
	if existing and existing.Parent then
		existing:Destroy()
	end
	tableServiceByKey[key] = nil

	if not potModel then
		return
	end
	local origin = plotOrigin(plotIndex)
	local pad = PadConfig.ById[tableId]
	if not origin or not pad then
		return
	end

	local floorY = if pad.LocalOffset[2] >= 25 then 27.9 elseif pad.LocalOffset[2] >= 12 then 14.4 else 0.0
	local tableTopCF = origin * CFrame.new(pad.LocalOffset[1], floorY + 3.1, pad.LocalOffset[3])

	local folder = Instance.new("Folder")
	folder.Name = "Service_" .. key
	folder.Parent = serviceFolder
	tableServiceByKey[key] = folder

	cloneAssetOrFallback(potModel, tableTopCF, folder)
	local heroDishId = AssetCatalog.GetHeroDishModel(dishRarity, dishId)
	cloneAssetOrFallback(heroDishId, tableTopCF * CFrame.new(2.1, 0, 1.2), folder)
end

-- Refreshes the player's 4 visible Batch D Staff Anchor Rigs + Rank Accessories whenever Staff tiers upgrade
function NPCAnimatorController.SyncStaffVisuals(plotIndex: number?, profile: any)
	if not plotIndex or type(profile) ~= "table" or type(profile.Staff) ~= "table" then
		return
	end
	local origin = plotOrigin(plotIndex)
	if not origin or not staffFolder then
		return
	end

	local cookLv = StaffConfig.GetHighestRoleTier(profile.Staff.Cook)
	local serverLv = StaffConfig.GetHighestRoleTier(profile.Staff.Server)
	local managerLv = StaffConfig.GetHighestRoleTier(profile.Staff.Manager)
	local performerLv = StaffConfig.GetHighestRoleTier(profile.Staff.Performer)
	local sig = string.format("%d|%s|%d|%d|%d|%d", plotIndex, currentLOD(), cookLv, serverLv, managerLv, performerLv)
	if sig == lastStaffSignature then
		return
	end
	lastStaffSignature = sig

	staffFolder:ClearAllChildren()
	local roleTiers = {
		Cook = cookLv,
		Server = serverLv,
		Manager = managerLv,
		Performer = performerLv,
	}

	for role, tier in pairs(roleTiers) do
		local st = STAFF_STATIONS[role]
		if st then
			local rigId = StaffConfig.AnchorRigByTier[tier] or "StaffAnchor_Lv01_Rookie"
			local rigCF = origin * CFrame.new(st.Offset) * CFrame.Angles(0, math.rad(st.YawDeg), 0)
			cloneAssetOrFallback(rigId, rigCF, staffFolder)

			local accMap = StaffConfig.AccessoryByRoleAndTier[role]
			local accId = if accMap then accMap[tier] else nil
			if accId then
				cloneAssetOrFallback(accId, rigCF * CFrame.new(0, 3.8, -1.2), staffFolder)
			end
		end
	end
end

function NPCAnimatorController.SetLowFX(enabled: boolean)
	if lowFXMode ~= enabled then
		lowFXMode = enabled
		lastStaffSignature = ""
	end
end

function NPCAnimatorController.Init()
	npcFolder = Instance.new("Folder")
	npcFolder.Name = "ClientAnimatedNPCs"
	npcFolder.Parent = Workspace

	staffFolder = Instance.new("Folder")
	staffFolder.Name = "ClientStaffVisuals"
	staffFolder.Parent = Workspace

	serviceFolder = Instance.new("Folder")
	serviceFolder.Name = "ClientTableServiceVisuals"
	serviceFolder.Parent = Workspace

	-- Spawn lightweight ambient night-market avenue pedestrians (14 total across central promenade)
	local palette = {
		Color3.fromHex("8B1E14"),
		Color3.fromHex("F5B841"),
		Color3.fromHex("FFF8EE"),
		Color3.fromHex("2E8B57"),
		Color3.fromHex("3FD8F5"),
	}
	for i = 1, 14 do
		local dir = if i % 2 == 0 then 1 else -1
		local laneX = dir * (2.5 + (i % 4) * 2.4)
		local p = makeDinerCapsule(palette[(i % #palette) + 1])
		table.insert(streetWalkers, {
			Root = p,
			IsModel = false,
			BaseY = 2.2,
			LaneX = laneX,
			DirZ = dir,
			PosZ = -95 + (i * 13.5),
			Speed = 7.5 + (i % 3) * 1.4,
			BobPhase = i * 0.7,
		})
	end

	-- React to lightweight server DiningVisualEvents (Seating + Live Pot/Dish Swap + Express Elevator Checkout)
	Remotes.GetEvent(Remotes.Events.DiningVisualEvent).OnClientEvent:Connect(function(ev: any)
		if type(ev) ~= "table" or not PLOT_LAYOUT[ev.PlotIndex] then
			return
		end

		if ev.Action == "SeatParty" and type(ev.TableId) == "string" then
			updateTableServiceVisual(ev.PlotIndex, ev.TableId, ev.PotModel, ev.DishRarity, ev.DishId)
		elseif ev.Action == "CheckoutViaCashier" and type(ev.TableId) == "string" then
			updateTableServiceVisual(ev.PlotIndex, ev.TableId, nil, nil, nil)
		end

		if lowFXMode and #activeTrips >= 8 then
			return
		end

		local plotBase = PLOT_LAYOUT[ev.PlotIndex].Pos
		local floorY = if ev.Floor == 3 or ev.FromFloor == 3 then 29.5 elseif ev.Floor == 2 or ev.FromFloor == 2 then 16.0 else 2.2

		if ev.Action == "SeatParty" then
			local leader = makeDinerCapsule(if ev.CustomerLv >= 16 then Color3.fromHex("F5B841") else Color3.fromHex("8B1E14"))
			local followers = {}
			-- TRAP 2: 1 Leader + synced follower offsets for 8-12 seat Lazy Susan Banquet groups!
			if ev.IsBanquetGroup then
				local followerCount = if lowFXMode then 2 else 4
				for f = 1, followerCount do
					local offset = Vector3.new((f % 2 == 0 and 1.8 or -1.8), 0, -f * 1.4)
					table.insert(followers, {
						Part = makeDinerCapsule(Color3.fromHex("FFF8EE")),
						Offset = offset,
					})
				end
			end
			table.insert(activeTrips, {
				Part = leader,
				FromPos = Vector3.new(0, 2.2, plotBase.Z),
				ToPos = plotBase + Vector3.new(0, floorY, 0),
				Elapsed = 0,
				Duration = if ev.Floor > 1 then 1.4 else 1.8,
				Followers = followers,
			})
		elseif ev.Action == "CheckoutViaCashier" then
			-- Upper-floor guests perform 0.5s Gold Lantern Express Elevator shimmer straight to Level 1 Cashier!
			local leader = makeDinerCapsule(Color3.fromHex("4EE44E"))
			table.insert(activeTrips, {
				Part = leader,
				FromPos = plotBase + Vector3.new(-17.5, floorY, 19.5),
				ToPos = plotBase + Vector3.new(-11.0, 2.2, -8.5),
				Elapsed = 0,
				Duration = if ev.UsedExpressElevator then 0.5 else 1.2,
				Followers = {},
			})
		end
	end)

	-- Single unified RenderStepped loop interpolating all walkers & active dining trips
	RunService.RenderStepped:Connect(function(dt: number)
		for _, w in ipairs(streetWalkers) do
			w.PosZ += w.DirZ * w.Speed * dt
			if w.PosZ > 98 then
				w.PosZ = -98
			elseif w.PosZ < -98 then
				w.PosZ = 98
			end
			w.BobPhase += dt * 7.5
			local bobY = w.BaseY + math.abs(math.sin(w.BobPhase)) * 0.25
			local cf = CFrame.new(w.LaneX, bobY, w.PosZ)
			if w.IsModel then
				(w.Root :: Model):PivotTo(cf)
			else
				(w.Root :: BasePart).CFrame = cf
			end
		end

		for i = #activeTrips, 1, -1 do
			local trip = activeTrips[i]
			trip.Elapsed += dt
			local alpha = math.clamp(trip.Elapsed / trip.Duration, 0, 1)
			local pos = trip.FromPos:Lerp(trip.ToPos, alpha)
			trip.Part.CFrame = CFrame.new(pos)
			for _, fl in ipairs(trip.Followers) do
				fl.Part.CFrame = CFrame.new(pos + fl.Offset)
			end
			if alpha >= 1 then
				trip.Part:Destroy()
				for _, fl in ipairs(trip.Followers) do
					fl.Part:Destroy()
				end
				table.remove(activeTrips, i)
			end
		end
	end)
end

return NPCAnimatorController
