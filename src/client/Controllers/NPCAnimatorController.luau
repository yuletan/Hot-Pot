--!strict
-- Client-Side Zero-Humanoid NPC, Curbside Taxi Drop-Offs, Staff Rig & Recessed Table Service Animator (TRAP 2 Compliant!)
-- * v2.2 72 × 60 plots: X = ±53, Z = -72 / 0 / +72; Elevator fixed at (30, y, -23.5); Cashier at (-28, y, -15.7).
-- * Recessed flange_y0 pot inserts scaled uniformly (1.00 / 1.27 / 1.73) flush at TableTopY.
-- * Curbside Taxi Drop-Offs: when a plot receives SeatParty, an ambient taxi may pull into the curb lane (|X| = 8.5,
--   capped to 1 stopping taxi per side, zero collision), pause ~1.5s, let 1-2 diners walk in, and drive off.
-- * Zero Roblox Humanoids or PathfindingService calls on either server or client!

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AssetCatalog = require(Shared.Config.AssetCatalog)
local PadConfig = require(Shared.Config.PadConfig)
local PotConfig = require(Shared.Config.PotConfig)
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

type DropoffTaxi = {
	Root: Instance,
	IsModel: boolean,
	HalfHeight: number,
	Side: number,
	CurbX: number,
	StopZ: number,
	Elapsed: number,
	TotalDur: number,
	SpawnedDiners: boolean,
	PlotIndex: number,
}

local NPCAnimatorController = {}

local npcFolder: Folder
local staffFolder: Folder
local serviceFolder: Folder
local streetWalkers: { StreetWalker } = {}
local activeTrips: { ShimmerAgent } = {}
local activeTaxis: { DropoffTaxi } = {}
local tableServiceByKey: { [string]: Folder } = {}
local lowFXMode = false
local isTouchOnly = UserInputService.TouchEnabled and (not UserInputService.KeyboardEnabled)
local lastStaffSignature = ""

local PLOT_LAYOUT = {
	[1] = { Side = -1, Pos = Vector3.new(-53, 0, -72) },
	[2] = { Side = -1, Pos = Vector3.new(-53, 0, 0) },
	[3] = { Side = -1, Pos = Vector3.new(-53, 0, 72) },
	[4] = { Side = 1, Pos = Vector3.new(53, 0, -72) },
	[5] = { Side = 1, Pos = Vector3.new(53, 0, 0) },
	[6] = { Side = 1, Pos = Vector3.new(53, 0, 72) },
}

local STAFF_STATIONS = {
	Cook = { Offset = Vector3.new(27.5, 0, 8.5), YawDeg = 90 },
	Server = { Offset = Vector3.new(-8.0, 0, 0.0), YawDeg = 0 },
	Manager = { Offset = Vector3.new(-24.5, 0, -10.0), YawDeg = 180 },
	Performer = { Offset = Vector3.new(0.0, 1.2, 24.25), YawDeg = 0 },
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

local function applyUniformScale(inst: Instance, scaleVal: number)
	if math.abs(scaleVal - 1.0) < 0.001 then
		return
	end
	if inst:IsA("Model") then
		pcall(function()
			inst:ScaleTo(scaleVal)
		end)
	elseif inst:IsA("BasePart") then
		inst.Size *= scaleVal
	end
end

local function cloneAssetOrFallback(assetId: string, cf: CFrame, parent: Instance, scaleVal: number?): (Instance, boolean)
	local s = scaleVal or 1.0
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
		applyUniformScale(clone, s)
		clone:PivotTo(cf)
		clone.Parent = parent
		return clone, true
	end

	local entry = AssetCatalog.Get(assetId)
	local rawSz = if entry then Vector3.new(entry.SizeStuds[1], entry.SizeStuds[2], entry.SizeStuds[3]) else Vector3.new(2, 4, 2)
	local sz = rawSz * s
	local p = Instance.new("Part")
	p.Name = assetId
	p.Size = sz
	local yOff = if entry and entry.PivotNote == "flange_y0" then 0 else sz.Y * 0.5
	p.CFrame = cf * CFrame.new(0, yOff, 0)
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

-- Spawns live v2.2 recessed flange_y0 Hot Pot Vessel (uniformly scaled 1.00 / 1.27 / 1.73) + Hero Dish Platter
local function updateTableServiceVisual(
	plotIndex: number,
	tableId: string,
	potModel: string?,
	potScale: number?,
	tableTopY: number?,
	dishRarity: string?,
	dishId: string?
)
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

	local anchor = PadConfig.GetTableAnchor(pad)
	local topY = tableTopY or PotConfig.GetTableTopYForRoomType(pad.RoomType)
	local pScale = potScale or PotConfig.GetScaleForRoomType(pad.RoomType)
	local tableTopCF = origin * CFrame.new(anchor[1], topY, anchor[3])

	local folder = Instance.new("Folder")
	folder.Name = "Service_" .. key
	folder.Parent = serviceFolder
	tableServiceByKey[key] = folder

	cloneAssetOrFallback(potModel, tableTopCF, folder, pScale)
	local heroDishId = AssetCatalog.GetHeroDishModel(dishRarity, dishId)
	cloneAssetOrFallback(heroDishId, tableTopCF * CFrame.new(2.1 * pScale * 0.85, 0, 1.2 * pScale * 0.85), folder, 1.0)
end

-- Attempts to spawn 1 curbside drop-off taxi per plot side (zero collision, pulls in, pauses ~1.5s, drops off 1-2 diners)
local function trySpawnCurbsideTaxi(plotIndex: number)
	if lowFXMode then
		return
	end
	local info = PLOT_LAYOUT[plotIndex]
	if not info then
		return
	end
	for _, tx in ipairs(activeTaxis) do
		if tx.Side == info.Side then
			return -- Cap to 1 stopping taxi per plot side
		end
	end
	local inst, isModel = cloneAssetOrFallback("Veh_AmbientCar", CFrame.new(info.Side * 8.5, 0, info.Pos.Z - 36), npcFolder, 1.0)
	local entry = AssetCatalog.Get("Veh_AmbientCar")
	local halfH = if (not isModel and entry) then entry.SizeStuds[2] * 0.5 else 0
	table.insert(activeTaxis, {
		Root = inst,
		IsModel = isModel,
		HalfHeight = halfH,
		Side = info.Side,
		CurbX = info.Side * 8.5,
		StopZ = info.Pos.Z,
		Elapsed = 0,
		TotalDur = 6.5, -- 2.5s pull in + 1.5s drop-off pause + 2.5s pull away
		SpawnedDiners = false,
		PlotIndex = plotIndex,
	})
end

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
			cloneAssetOrFallback(rigId, rigCF, staffFolder, 1.0)

			local accMap = StaffConfig.AccessoryByRoleAndTier[role]
			local accId = if accMap then accMap[tier] else nil
			if accId then
				cloneAssetOrFallback(accId, rigCF * CFrame.new(0, 3.8, -1.2), staffFolder, 1.0)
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

	-- Lightweight ambient pedestrians strolling the Yu Garden sidewalks (outside Env_Road_20 vehicle lanes!)
	local palette = {
		Color3.fromHex("8B1E14"),
		Color3.fromHex("F5B841"),
		Color3.fromHex("FFF8EE"),
		Color3.fromHex("2E8B57"),
		Color3.fromHex("3FD8F5"),
	}
	local walkerCount = if (lowFXMode or isTouchOnly) then 12 else 18
	for i = 1, walkerCount do
		local side = if i % 2 == 0 then 1 else -1
		local dir = if i % 3 == 0 then -1 else 1
		local laneX = side * (12.8 + (i % 3) * 1.1) -- Sidewalk corridor |X| in [12.8..15.0], clear of bollards & road
		local p = makeDinerCapsule(palette[(i % #palette) + 1])
		table.insert(streetWalkers, {
			Root = p,
			IsModel = false,
			BaseY = 2.2,
			LaneX = laneX,
			DirZ = dir,
			PosZ = -102 + (i * (204 / walkerCount)),
			Speed = 6.8 + (i % 3) * 1.3,
			BobPhase = i * 0.7,
		})
	end

	Remotes.GetEvent(Remotes.Events.DiningVisualEvent).OnClientEvent:Connect(function(ev: any)
		if type(ev) ~= "table" or not PLOT_LAYOUT[ev.PlotIndex] then
			return
		end

		if ev.Action == "SeatParty" and type(ev.TableId) == "string" then
			updateTableServiceVisual(ev.PlotIndex, ev.TableId, ev.PotModel, ev.PotScale, ev.TableTopY, ev.DishRarity, ev.DishId)
			if (ev.CustomerLv or 1) >= 10 then
				trySpawnCurbsideTaxi(ev.PlotIndex)
			end
		elseif ev.Action == "CheckoutViaCashier" and type(ev.TableId) == "string" then
			updateTableServiceVisual(ev.PlotIndex, ev.TableId, nil, nil, nil, nil, nil)
		end

		if lowFXMode and #activeTrips >= 8 then
			return
		end

		local origin = plotOrigin(ev.PlotIndex)
		local info = PLOT_LAYOUT[ev.PlotIndex]
		if not origin or not info then
			return
		end
		local floorY = if ev.Floor == 3 or ev.FromFloor == 3 then 30.7 elseif ev.Floor == 2 or ev.FromFloor == 2 then 16.7 else 2.2
		local elevLocal = PadConfig.ELEVATOR_POS
		local cashLocal = PadConfig.CASHIER_COLLECT_POS

		if ev.Action == "SeatParty" then
			local leader = makeDinerCapsule(if (ev.CustomerLv or 1) >= 16 then Color3.fromHex("F5B841") else Color3.fromHex("8B1E14"))
			local followers = {}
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
				FromPos = Vector3.new(info.Side * 14.0, 2.2, info.Pos.Z),
				ToPos = (origin * CFrame.new(0, floorY, 0)).Position,
				Elapsed = 0,
				Duration = if (ev.Floor or 1) > 1 then 1.4 else 1.8,
				Followers = followers,
			})
		elseif ev.Action == "CheckoutViaCashier" then
			-- Upper-floor guests perform 0.5s Gold Lantern Express Elevator shimmer from (30, y, -23.5) -> L1 Cashier (-28, 2.2, -15.7)!
			local leader = makeDinerCapsule(Color3.fromHex("4EE44E"))
			table.insert(activeTrips, {
				Part = leader,
				FromPos = (origin * CFrame.new(elevLocal[1], floorY, elevLocal[3])).Position,
				ToPos = (origin * CFrame.new(cashLocal[1], 2.2, cashLocal[3])).Position,
				Elapsed = 0,
				Duration = if ev.UsedExpressElevator then 0.5 else 1.2,
				Followers = {},
			})
		end
	end)

	RunService.RenderStepped:Connect(function(dt: number)
		-- 1. Sidewalk ambient pedestrians
		for _, w in ipairs(streetWalkers) do
			w.PosZ += w.DirZ * w.Speed * dt
			if w.PosZ > 104 then
				w.PosZ = -104
			elseif w.PosZ < -104 then
				w.PosZ = 104
			end
			w.BobPhase += dt * 7.2
			local bobY = w.BaseY + math.abs(math.sin(w.BobPhase)) * 0.25
			local cf = CFrame.new(w.LaneX, bobY, w.PosZ)
			if w.IsModel then
				(w.Root :: Model):PivotTo(cf)
			else
				(w.Root :: BasePart).CFrame = cf
			end
		end

		-- 2. Curbside taxi drop-offs (pull in -> 1.5s pause + spawn 1-2 diners -> pull away)
		for i = #activeTaxis, 1, -1 do
			local tx = activeTaxis[i]
			tx.Elapsed += dt
			local z: number
			if tx.Elapsed < 2.5 then
				local a = tx.Elapsed / 2.5
				z = (tx.StopZ - 36) + 36 * (1 - (1 - a) * (1 - a))
			elseif tx.Elapsed < 4.0 then
				z = tx.StopZ
				if not tx.SpawnedDiners then
					tx.SpawnedDiners = true
					local origin = plotOrigin(tx.PlotIndex)
					if origin then
						local leader = makeDinerCapsule(Color3.fromHex("F5B841"))
						table.insert(activeTrips, {
							Part = leader,
							FromPos = Vector3.new(tx.Side * 11.2, 2.2, tx.StopZ),
							ToPos = (origin * CFrame.new(-32.0, 2.2, 0)).Position,
							Elapsed = 0,
							Duration = 1.6,
							Followers = {
								{ Part = makeDinerCapsule(Color3.fromHex("FFF8EE")), Offset = Vector3.new(0, 0, -1.6) },
							},
						})
					end
				end
			else
				local a = math.clamp((tx.Elapsed - 4.0) / 2.5, 0, 1)
				z = tx.StopZ + 36 * (a * a)
			end
			local cf = CFrame.new(tx.CurbX, tx.HalfHeight, z) * CFrame.Angles(0, math.pi, 0)
			if tx.IsModel then
				(tx.Root :: Model):PivotTo(cf)
			else
				(tx.Root :: BasePart).CFrame = cf
			end
			if tx.Elapsed >= tx.TotalDur then
				tx.Root:Destroy()
				table.remove(activeTaxis, i)
			end
		end

		-- 3. Active diner walk & elevator shimmer trips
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
