--!strict
-- 6-Plot Yu Garden Night-Market Street Ownership, Coordinate Anchors & Modular 4-LOD Asset Spawner (v2.2 72 × 60)
-- * Plot centers: X = ±53.0, Z = -72 / 0 / +72; size = 72 × 60 studs (6 × 5 exact 12-stud bays).
-- * Exact 12.0-stud Modified-B1 delivery alleys at Z = ±36; front street curb |X| = 17.0; rear edge |X| = 89.0.
-- * Unowned plots spawn Shell_PlotFront_12 + Prop_LanternRow_12 hoarding (zero bare slabs in the street!).
-- * Floor slabs: F1 Y=0.0, F2 Y=14.5, F3 Y=28.5. Fixed Express Elevator at (30, y, -23.5).
-- * Camera-zone smart wall tagging: visual meshes non-collidable + invisible solid colliders for Baojian & Pavilion.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AssetCatalog = require(Shared.Config.AssetCatalog)
local PadConfig = require(Shared.Config.PadConfig)
local Remotes = require(Shared.Net.Remotes)

export type PlotRecord = {
	PlotIndex: number,
	Side: number, -- -1 West, +1 East
	Origin: CFrame,
	OwnerUserId: number?,
	Folder: Folder,
	CashierPos: Vector3,
	RearDockPos: Vector3,
	DineHerePos: Vector3,
	ElevatorPos: Vector3,
}

local PlotService = {}

local plots: { [number]: PlotRecord } = {}
local userIdToPlot: { [number]: number } = {}

-- Exact v2.2 72 × 60 stud coordinates (front street curb at |X|=17, alleys at Z=±36, rear dock edge at |X|=89)
local PLOT_LAYOUT = {
	{ Index = 1, Side = -1, Pos = Vector3.new(-53, 0, -72) },
	{ Index = 2, Side = -1, Pos = Vector3.new(-53, 0, 0) },
	{ Index = 3, Side = -1, Pos = Vector3.new(-53, 0, 72) },
	{ Index = 4, Side = 1, Pos = Vector3.new(53, 0, -72) },
	{ Index = 5, Side = 1, Pos = Vector3.new(53, 0, 0) },
	{ Index = 6, Side = 1, Pos = Vector3.new(53, 0, 72) },
}

local lastElevatorUse: { [number]: number } = {}
local FLOOR_HEIGHTS = { [1] = 0.5, [2] = 15.0, [3] = 29.0 }

local function createMarkerPart(name: string, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material, parent: Instance, canCollide: boolean?): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cf
	part.Anchored = true
	part.CanCollide = if canCollide ~= nil then canCollide else false
	part.Color = color
	part.Material = material
	part.Parent = parent
	return part
end

local function applyScaleToInstance(inst: Instance, scaleVec: { number }?)
	if not scaleVec then
		return
	end
	local sx, sy, sz = scaleVec[1] or 1, scaleVec[2] or 1, scaleVec[3] or 1
	if sx == 1 and sy == 1 and sz == 1 then
		return
	end
	if inst:IsA("Model") then
		if math.abs(sx - sy) < 0.001 and math.abs(sy - sz) < 0.001 then
			pcall(function()
				inst:ScaleTo(sx)
			end)
		else
			for _, desc in ipairs(inst:GetDescendants()) do
				if desc:IsA("BasePart") then
					desc.Size = Vector3.new(desc.Size.X * sx, desc.Size.Y * sy, desc.Size.Z * sz)
				end
			end
		end
	elseif inst:IsA("BasePart") then
		inst.Size = Vector3.new(inst.Size.X * sx, inst.Size.Y * sy, inst.Size.Z * sz)
	end
end

-- Spawns a cloned 4-LOD template from ReplicatedStorage.ModelAssets if imported, or returns nil
local function tryCloneAsset(assetId: string, name: string, cf: CFrame, parent: Instance, preferredLod: AssetCatalog.LODTier?, scaleVec: { number }?): Instance?
	if type((ReplicatedStorage :: any).FindFirstChild) ~= "function" then
		return nil
	end
	local assetFolder = ReplicatedStorage:FindFirstChild("ModelAssets")
	local template = AssetCatalog.FindTemplate(assetFolder, assetId, preferredLod or "M")
	if not template then
		return nil
	end
	local clone = template:Clone()
	clone.Name = name
	if clone:IsA("Model") then
		for _, desc in ipairs(clone:GetDescendants()) do
			if desc:IsA("BasePart") then
				desc.Anchored = true
			end
		end
		applyScaleToInstance(clone, scaleVec)
		clone:PivotTo(cf)
	elseif clone:IsA("BasePart") then
		clone.Anchored = true
		applyScaleToInstance(clone, scaleVec)
		clone.CFrame = cf
	end
	clone:SetAttribute("AssetId", assetId)
	clone.Parent = parent
	return clone
end

local function tagCameraAndAnimationAttrs(inst: Instance, piece: PadConfig.ModularPieceSpec, plotIndex: number)
	if piece.CameraZone then
		inst:SetAttribute("CameraZone", piece.CameraZone)
		inst:SetAttribute("PlotIndex", plotIndex)
	end
	if piece.FloorNum then
		inst:SetAttribute("FloorNum", piece.FloorNum)
		inst:SetAttribute("PlotIndex", plotIndex)
	end
	if piece.WallNormal then
		inst:SetAttribute("WallNormalX", piece.WallNormal[1])
		inst:SetAttribute("WallNormalZ", piece.WallNormal[2])
	end
	if piece.AnimatedRole then
		inst:SetAttribute("AnimatedRole", piece.AnimatedRole)
		inst:SetAttribute("PlotIndex", plotIndex)
	end
end

local function spawnPieceOrFallback(piece: PadConfig.ModularPieceSpec, pieceCF: CFrame, parent: Instance, allowCollide: boolean, plotIndex: number)
	local cloned = tryCloneAsset(piece.AssetId, piece.AssetId, pieceCF, parent, "M", piece.Scale)
	local entry = AssetCatalog.Get(piece.AssetId)
	local rawSz = if entry then Vector3.new(entry.SizeStuds[1], entry.SizeStuds[2], entry.SizeStuds[3]) else Vector3.new(4, 3, 4)
	local sx = if piece.Scale then piece.Scale[1] else 1
	local sy = if piece.Scale then piece.Scale[2] else 1
	local szScale = if piece.Scale then piece.Scale[3] else 1
	local sz = Vector3.new(rawSz.X * sx, rawSz.Y * sy, rawSz.Z * szScale)

	-- Camera rule: smart walls keep visual mesh non-collidable + separate invisible collider block
	if piece.CreateCollider then
		local visual = cloned
		if visual and visual:IsA("Model") then
			for _, desc in ipairs(visual:GetDescendants()) do
				if desc:IsA("BasePart") then
					desc.CanCollide = false
				end
			end
		elseif visual and visual:IsA("BasePart") then
			visual.CanCollide = false
		end
		local collider = createMarkerPart(
			piece.AssetId .. "_Collider",
			sz,
			pieceCF * CFrame.new(0, sz.Y * 0.5, 0),
			Color3.fromRGB(255, 255, 255),
			Enum.Material.SmoothPlastic,
			parent,
			true
		)
		collider.Transparency = 1
		collider:SetAttribute("IsCameraCollider", true)
	end

	if cloned then
		tagCameraAndAnimationAttrs(cloned, piece, plotIndex)
		return
	end

	-- Fallback part sized and tinted directly from AssetCatalog so Rojo builds run cleanly pre-Studio GLB import
	local col = if entry then Color3.fromHex(entry.FallbackColorHex) else Color3.fromRGB(139, 30, 20)
	local isNonColliding = piece.CreateCollider == true
		or (entry ~= nil and (entry.Category == "Carpet" or entry.Category == "Lighting" or entry.Category == "Decor"))
	local yOffset = if entry and entry.PivotNote == "flange_y0" then 0 else sz.Y * 0.5
	local part = createMarkerPart(
		piece.AssetId,
		sz,
		pieceCF * CFrame.new(0, yOffset, 0),
		col,
		Enum.Material.SmoothPlastic,
		parent,
		allowCollide and (not isNonColliding)
	)
	part:SetAttribute("AssetId", piece.AssetId)
	tagCameraAndAnimationAttrs(part, piece, plotIndex)
end

-- Spawns temporary Yu Garden hoarding frontage on unowned plots so the street never has empty holes!
local function ensureUnownedShell(plot: PlotRecord)
	if plot.Folder:FindFirstChild("UnownedShell") then
		return
	end
	local shellFolder = Instance.new("Folder")
	shellFolder.Name = "UnownedShell"
	shellFolder.Parent = plot.Folder

	for _, zOff in ipairs({ -24, -12, 0, 12, 24 }) do
		local bayCF = plot.Origin * CFrame.new(-35.3, 0, zOff) * CFrame.Angles(0, math.rad(90), 0)
		local spawned = tryCloneAsset("Shell_PlotFront_12", "Shell_PlotFront_12", bayCF, shellFolder, "L")
		if not spawned then
			createMarkerPart("Shell_PlotFront_12", Vector3.new(12, 13.5, 1.4), bayCF * CFrame.new(0, 6.75, 0), Color3.fromHex("E9DAC8"), Enum.Material.SmoothPlastic, shellFolder, true)
		end
		local lantCF = plot.Origin * CFrame.new(-36.6, 12.6, zOff) * CFrame.Angles(0, math.rad(90), 0)
		tryCloneAsset("Prop_LanternRow_12", "Prop_LanternRow_12", lantCF, shellFolder, "L")
	end
end

local function clearUnownedShell(plot: PlotRecord)
	local existing = plot.Folder:FindFirstChild("UnownedShell")
	if existing then
		existing:Destroy()
	end
end

local function applyDisplayFont(lbl: TextLabel)
	if Font ~= nil then
		lbl.FontFace = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.ExtraBold)
	end
end

local function createElevatorPad(plot: PlotRecord, floorNum: number, parent: Instance)
	local padName = "ElevatorPad_F" .. tostring(floorNum)
	if parent:FindFirstChild(padName) then
		return
	end
	local y = FLOOR_HEIGHTS[floorNum] or 0.5
	local elev = PadConfig.ELEVATOR_POS
	local cf = plot.Origin * CFrame.new(elev[1], y, elev[3])
	local pad = createMarkerPart(padName, Vector3.new(5.5, 0.5, 5.5), cf, Color3.fromRGB(245, 184, 65), Enum.Material.Neon, parent, true)
	pad:SetAttribute("PlotIndex", plot.PlotIndex)
	pad:SetAttribute("PadRole", "ExpressElevator")
	pad:SetAttribute("FloorNumber", floorNum)

	local bb = Instance.new("BillboardGui")
	bb.Name = "ElevatorLabel"
	bb.Size = UDim2.fromOffset(180, 48)
	bb.StudsOffset = Vector3.new(0, 4.2, 0)
	bb.MaxDistance = 80
	bb.Parent = pad

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.fromScale(1, 1)
	lbl.BackgroundColor3 = Color3.fromRGB(139, 30, 20)
	applyDisplayFont(lbl)
	lbl.TextColor3 = Color3.fromRGB(245, 184, 65)
	lbl.TextScaled = true
	lbl.Text = string.format("GOLD ELEVATOR (F%d)", floorNum)
	lbl.Parent = bb
end

local function mountYuGardenStreetDressing(worldFolder: Folder)
	if worldFolder:FindFirstChild("YuGardenStreetDressing") then
		return
	end
	local streetFolder = Instance.new("Folder")
	streetFolder.Name = "YuGardenStreetDressing"
	streetFolder.Parent = worldFolder

	-- One-way 22-stud Yu Garden road tiles down the center X=0 (Z = -96..+96)
	for z = -96, 96, 24 do
		local roadCF = CFrame.new(0, -0.2, z)
		tryCloneAsset("Env_Road_20", "Env_Road_" .. tostring(z), roadCF, streetFolder, "M")
	end

	-- North & South Paifang archways framing where traffic spawns/exits
	tryCloneAsset("Env_Paifang", "Env_Paifang_North", CFrame.new(0, 0, -112), streetFolder, "M")
	tryCloneAsset("Env_Paifang", "Env_Paifang_South", CFrame.new(0, 0, 112) * CFrame.Angles(0, math.pi, 0), streetFolder, "M")

	-- Sidewalk bollard rows along curb |X|=16.5 (leaving clear entrance gaps at plot centers Z = -72, 0, +72!)
	for _, side in ipairs({ -1, 1 }) do
		for _, z in ipairs({ -90, -54, -18, 18, 54, 90 }) do
			local bCF = CFrame.new(side * 16.5, 0, z) * CFrame.Angles(0, math.rad(90), 0)
			tryCloneAsset("Env_BollardRow_12", "Bollard_" .. tostring(side) .. "_" .. tostring(z), bCF, streetFolder, "L")
		end
		-- Low rear screening wall with open gates at |X|=89.5 so players still see trucks & rigs!
		for _, z in ipairs({ -96, -84, -60, -48, -24, -12, 12, 24, 48, 60, 84, 96 }) do
			local wCF = CFrame.new(side * 89.5, 0, z) * CFrame.Angles(0, math.rad(90), 0)
			tryCloneAsset("Env_RearWallGate_12", "RearGate_" .. tostring(side) .. "_" .. tostring(z), wCF, streetFolder, "L")
		end
	end
end

function PlotService.Init()
	local worldFolder = Workspace:FindFirstChild("NightMarketWorld") :: Folder?
	if not worldFolder then
		worldFolder = Instance.new("Folder")
		worldFolder.Name = "NightMarketWorld"
		worldFolder.Parent = Workspace
	end

	-- Mount Batch E 4-LOD Night-Market world base if imported + v2.1 Yu Garden street dressing
	local mapMounted = worldFolder:FindFirstChild("Map_NightMarket") ~= nil
	if not mapMounted then
		mapMounted = tryCloneAsset("Map_NightMarket", "Map_NightMarket", CFrame.new(0, 0, 0), worldFolder, "M") ~= nil
	end
	mountYuGardenStreetDressing(worldFolder)

	if not worldFolder:FindFirstChild("NightMarketBaseFloor") then
		local baseFloor = createMarkerPart(
			"NightMarketBaseFloor",
			if mapMounted then Vector3.new(214, 2, 260) else Vector3.new(380, 2, 260),
			CFrame.new(0, -1, 0),
			Color3.fromRGB(54, 46, 44),
			Enum.Material.Cobblestone,
			worldFolder,
			true
		)
		if mapMounted then
			baseFloor.Transparency = 1
		end
	end
	if not worldFolder:FindFirstChild("NightMarketSpawn") then
		local spawnLoc = Instance.new("SpawnLocation")
		spawnLoc.Name = "NightMarketSpawn"
		spawnLoc.Size = Vector3.new(12, 1, 12)
		spawnLoc.CFrame = CFrame.new(0, 0.5, -18)
		spawnLoc.Anchored = true
		spawnLoc.CanCollide = true
		spawnLoc.Neutral = true
		spawnLoc.Color = Color3.fromRGB(139, 30, 20)
		spawnLoc.Material = Enum.Material.SmoothPlastic
		spawnLoc.Parent = worldFolder
	end

	local rootFolder = Workspace:FindFirstChild("TycoonPlots") :: Folder?
	if not rootFolder then
		rootFolder = Instance.new("Folder")
		rootFolder.Name = "TycoonPlots"
		rootFolder.Parent = Workspace
	end

	local pSize = PadConfig.PLOT_SIZE
	local cashOff = PadConfig.CASHIER_COLLECT_POS
	local dockOff = PadConfig.REAR_DOCK_POS
	local elevOff = PadConfig.ELEVATOR_POS

	for _, info in ipairs(PLOT_LAYOUT) do
		local yaw = if info.Side == 1 then 0 else math.pi
		local origin = CFrame.new(info.Pos) * CFrame.Angles(0, yaw, 0)

		local pFolder = Instance.new("Folder")
		pFolder.Name = "Plot_" .. tostring(info.Index)
		pFolder.Parent = rootFolder

		-- Collidable ground floor slab per plot (72 × 60 studs exact v2.2 footprint!)
		createMarkerPart(
			"PlotGroundSlab",
			Vector3.new(pSize[1], 0.6, pSize[2]),
			origin * CFrame.new(0, -0.3, 0),
			Color3.fromRGB(235, 224, 210),
			Enum.Material.SmoothPlastic,
			pFolder,
			true
		)

		-- Key functional anchor CFrames relative to plot origin
		local cashierCF = origin * CFrame.new(cashOff[1], cashOff[2], cashOff[3])
		local rearDockCF = origin * CFrame.new(dockOff[1], dockOff[2], dockOff[3])
		local dineHereCF = origin * CFrame.new(-38.0, 0.5, 6.5)
		local elevatorCF = origin * CFrame.new(elevOff[1], elevOff[2], elevOff[3])

		local function attachPadSign(parentPart: BasePart, signName: string, titleText: string, bgColor: Color3, textColor: Color3, yOffset: number)
			local bb = Instance.new("BillboardGui")
			bb.Name = signName
			bb.Size = UDim2.fromOffset(180, 54)
			bb.StudsOffset = Vector3.new(0, yOffset, 0)
			bb.MaxDistance = 85
			bb.AlwaysOnTop = false
			bb.Parent = parentPart

			local bg = Instance.new("Frame")
			bg.Name = "Card"
			bg.Size = UDim2.fromScale(1, 1)
			bg.BackgroundColor3 = bgColor
			bg.BorderSizePixel = 0
			bg.Parent = bb

			local corner = Instance.new("UICorner")
			corner.CornerRadius = UDim.new(0, 10)
			corner.Parent = bg

			local stroke = Instance.new("UIStroke")
			stroke.Color = Color3.fromRGB(30, 21, 20)
			stroke.Thickness = 2.5
			stroke.Parent = bg

			local lbl = Instance.new("TextLabel")
			lbl.Name = "Label"
			lbl.Size = UDim2.new(1, -10, 1, -6)
			lbl.Position = UDim2.fromOffset(5, 3)
			lbl.BackgroundTransparency = 1
			applyDisplayFont(lbl)
			lbl.TextColor3 = textColor
			lbl.TextScaled = true
			lbl.Text = titleText
			lbl.Parent = bg
		end

		-- Spawn tactile glowing Collect Cash Pad, Rear Dock Pad, and [DINE HERE!] Customer Mode Pad
		local cashPad = createMarkerPart("CollectCashPad", Vector3.new(4.8, 0.4, 4.8), cashierCF, Color3.fromRGB(78, 228, 78), Enum.Material.Neon, pFolder, false)
		cashPad:SetAttribute("PlotIndex", info.Index)
		cashPad:SetAttribute("PadRole", "CollectCash")
		tryCloneAsset("Prop_CashStackBundle", "CashStackVisual", cashierCF * CFrame.new(0, 0.25, 0), cashPad, "M")
		attachPadSign(cashPad, "CashPadBillboard", "COLLECT CASH\n$0", Color3.fromRGB(31, 138, 46), Color3.fromRGB(255, 248, 238), 4.6)

		local dockPad = createMarkerPart("RearDockPickupPad", Vector3.new(5.5, 0.4, 10.0), rearDockCF, Color3.fromRGB(245, 184, 65), Enum.Material.Neon, pFolder, false)
		dockPad:SetAttribute("PlotIndex", info.Index)
		dockPad:SetAttribute("PadRole", "RearDock")
		tryCloneAsset("Prop_SupplyCrate_Std", "DockCrateVisual", rearDockCF * CFrame.new(0, 0.25, -2.5), dockPad, "M")
		attachPadSign(dockPad, "DockPadBillboard", "SUPPLIES DOCK\nCollect Crates", Color3.fromRGB(139, 30, 20), Color3.fromRGB(245, 184, 65), 4.8)

		local dinePad = createMarkerPart("DineHerePad", Vector3.new(3.6, 0.4, 5.2), dineHereCF, Color3.fromRGB(63, 216, 245), Enum.Material.Neon, pFolder, false)
		dinePad:SetAttribute("PlotIndex", info.Index)
		dinePad:SetAttribute("PadRole", "DineHere")
		tryCloneAsset("Pad_DineHerePedestal", "DineHerePedestalVisual", dineHereCF * CFrame.new(0, -0.5, 0) * CFrame.Angles(0, math.rad(-90), 0), dinePad, "M")
		attachPadSign(dinePad, "DineHereBillboard", "[DINE HERE!]\nVisit & Review", Color3.fromRGB(28, 108, 146), Color3.fromRGB(255, 248, 238), 5.0)

		local rec: PlotRecord = {
			PlotIndex = info.Index,
			Side = info.Side,
			Origin = origin,
			OwnerUserId = nil,
			Folder = pFolder,
			CashierPos = cashierCF.Position,
			RearDockPos = rearDockCF.Position,
			DineHerePos = dineHereCF.Position,
			ElevatorPos = elevatorCF.Position,
		}
		plots[info.Index] = rec
		ensureUnownedShell(rec)
	end

	-- Teleport Home remote (from More/Settings modal)
	Remotes.GetEvent(Remotes.Events.RequestTeleportHome).OnServerEvent:Connect(function(player: Player)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not plot then
			return
		end
		local char = player.Character
		if char and char.PrimaryPart then
			local spawnCF = plot.Origin * CFrame.new(-38.0, 3.5, 0)
			char:PivotTo(spawnCF)
		end
	end)

	-- Gold Lantern Express Elevator player transport across Floors 1 -> 2 -> 3 -> 1 at fixed (30, y, -23.5)
	Remotes.GetEvent(Remotes.Events.RequestUseElevator).OnServerEvent:Connect(function(player: Player, targetFloorArg: any)
		local now = os.clock()
		if (now - (lastElevatorUse[player.UserId] or 0)) < 0.75 then
			return
		end
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not plot then
			return
		end
		local unlocks = plot.Folder:FindFirstChild("UnlockedAssets")
		if not unlocks then
			return
		end
		local hasFloor2 = unlocks:FindFirstChild("z2_mezzanine_unlock") ~= nil
		local hasFloor3 = unlocks:FindFirstChild("z3_rooftop_unlock") ~= nil
		if not hasFloor2 then
			return
		end

		local char = player.Character
		local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
		if not root then
			return
		end

		local currentFloor = if root.Position.Y >= 22 then 3 elseif root.Position.Y >= 9 then 2 else 1
		local currentElevPos = (plot.Origin * CFrame.new(elevOff[1], FLOOR_HEIGHTS[currentFloor], elevOff[3])).Position
		if (root.Position - currentElevPos).Magnitude > 14 then
			return
		end

		local maxFloor = if hasFloor3 then 3 else 2
		local nextFloor = (currentFloor % maxFloor) + 1
		if type(targetFloorArg) == "number" and targetFloorArg == targetFloorArg then
			local req = math.floor(targetFloorArg)
			if req >= 1 and req <= maxFloor and req ~= currentFloor then
				nextFloor = req
			end
		end

		lastElevatorUse[player.UserId] = now
		local destCF = plot.Origin * CFrame.new(elevOff[1], FLOOR_HEIGHTS[nextFloor] + 3.5, elevOff[3] + 5.0)
		char:PivotTo(destCF)
	end)
end

function PlotService.AssignPlot(player: Player): PlotRecord?
	if userIdToPlot[player.UserId] then
		local existing = plots[userIdToPlot[player.UserId]]
		Remotes.GetEvent(Remotes.Events.PlotAssigned):FireClient(player, existing.PlotIndex)
		return existing
	end
	for i = 1, 6 do
		if plots[i] and plots[i].OwnerUserId == nil then
			plots[i].OwnerUserId = player.UserId
			userIdToPlot[player.UserId] = i
			plots[i].Folder:SetAttribute("OwnerUserId", player.UserId)
			plots[i].Folder:SetAttribute("OwnerName", player.DisplayName)
			clearUnownedShell(plots[i])
			Remotes.GetEvent(Remotes.Events.PlotAssigned):FireClient(player, i)
			return plots[i]
		end
	end
	return nil
end

function PlotService.ReleasePlot(userId: number)
	local idx = userIdToPlot[userId]
	lastElevatorUse[userId] = nil
	if not idx then
		return
	end
	local plot = plots[idx]
	if plot then
		plot.OwnerUserId = nil
		plot.Folder:SetAttribute("OwnerUserId", nil)
		plot.Folder:SetAttribute("OwnerName", nil)
		local unlocksFolder = plot.Folder:FindFirstChild("UnlockedAssets")
		if unlocksFolder then
			unlocksFolder:Destroy()
		end
		local greenFolder = plot.Folder:FindFirstChild("GreenPads")
		if greenFolder then
			greenFolder:Destroy()
		end
		local elevFolder = plot.Folder:FindFirstChild("ElevatorPads")
		if elevFolder then
			elevFolder:Destroy()
		end
		ensureUnownedShell(plot)
	end
	userIdToPlot[userId] = nil
end

function PlotService.GetPlotForUser(userId: number): PlotRecord?
	local idx = userIdToPlot[userId]
	return if idx then plots[idx] else nil
end

function PlotService.GetPlotByIndex(index: number): PlotRecord?
	return plots[index]
end

function PlotService.GetAllPlots(): { [number]: PlotRecord }
	return plots
end

-- Spawns modular multi-piece 4-LOD assembly (from ReplicatedStorage.ModelAssets if imported, or AssetCatalog-sized fallbacks)
function PlotService.SpawnUnlockedPadVisual(plot: PlotRecord, padSpec: PadConfig.PadSpec)
	local unlocks = plot.Folder:FindFirstChild("UnlockedAssets") :: Folder?
	if not unlocks then
		unlocks = Instance.new("Folder")
		unlocks.Name = "UnlockedAssets"
		unlocks.Parent = plot.Folder
	end
	if unlocks:FindFirstChild(padSpec.Id) then
		return
	end

	local offset = padSpec.LocalOffset
	local baseFloorY = if offset[2] >= 25 then 28.5 elseif offset[2] >= 12 then 14.5 else 0.0
	local padBaseCF = plot.Origin * CFrame.new(offset[1], baseFloorY, offset[3])

	-- Spawn collidable 70 × 58 Mezzanine/Rooftop slabs & Gold Lantern Express Elevator pads when upper floors unlock
	if padSpec.Id == "z2_mezzanine_unlock" then
		local slab = createMarkerPart(
			"Zone2_MezzanineFloorSlab",
			Vector3.new(70, 0.8, 58),
			plot.Origin * CFrame.new(0, 14.1, 0),
			Color3.fromRGB(224, 206, 184),
			Enum.Material.WoodPlanks,
			unlocks,
			true
		)
		slab:SetAttribute("FloorNum", 2)
		slab:SetAttribute("PlotIndex", plot.PlotIndex)
		local elevFolder = plot.Folder:FindFirstChild("ElevatorPads") :: Folder?
		if not elevFolder then
			elevFolder = Instance.new("Folder")
			elevFolder.Name = "ElevatorPads"
			elevFolder.Parent = plot.Folder
		end
		createElevatorPad(plot, 1, elevFolder)
		createElevatorPad(plot, 2, elevFolder)
	elseif padSpec.Id == "z3_rooftop_unlock" then
		local slab = createMarkerPart(
			"Zone3_RooftopFloorSlab",
			Vector3.new(70, 0.8, 58),
			plot.Origin * CFrame.new(0, 28.1, 0),
			Color3.fromRGB(215, 224, 210),
			Enum.Material.Cobblestone,
			unlocks,
			true
		)
		slab:SetAttribute("FloorNum", 3)
		slab:SetAttribute("PlotIndex", plot.PlotIndex)
		local elevFolder = plot.Folder:FindFirstChild("ElevatorPads") :: Folder?
		if not elevFolder then
			elevFolder = Instance.new("Folder")
			elevFolder.Name = "ElevatorPads"
			elevFolder.Parent = plot.Folder
		end
		createElevatorPad(plot, 1, elevFolder)
		createElevatorPad(plot, 2, elevFolder)
		createElevatorPad(plot, 3, elevFolder)
	end

	local assembly = Instance.new("Model")
	assembly.Name = padSpec.Id
	assembly:SetAttribute("DisplayName", padSpec.DisplayName)
	assembly:SetAttribute("ModelAsset", padSpec.ModelAsset or "")

	local anchor = Instance.new("Part")
	anchor.Name = "AssemblyAnchor"
	anchor.Size = Vector3.new(1, 1, 1)
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CFrame = padBaseCF
	anchor.Parent = assembly
	assembly.PrimaryPart = anchor

	local allowCollide = (padSpec.Kind ~= "Structure")
	local pieces = padSpec.ModularPieces
	if pieces and #pieces > 0 then
		for _, piece in ipairs(pieces) do
			local refCF = if piece.PlotRelative then plot.Origin else padBaseCF
			local rot = CFrame.Angles(0, math.rad(piece.YawDeg or 0), 0)
			local pieceCF = refCF * CFrame.new(piece.Offset[1], piece.Offset[2], piece.Offset[3]) * rot
			spawnPieceOrFallback(piece, pieceCF, assembly, allowCollide, plot.PlotIndex)
		end
	elseif padSpec.ModelAsset and padSpec.ModelAsset ~= "" then
		spawnPieceOrFallback({ AssetId = padSpec.ModelAsset, Offset = { 0, 0, 0 }, YawDeg = 0 }, padBaseCF, assembly, allowCollide, plot.PlotIndex)
	end

	assembly.Parent = unlocks
end

-- Spawns or refreshes sequential glowing Green Tycoon Pads for all prerequisite-met pads
function PlotService.RefreshGreenPads(
	plot: PlotRecord,
	unlockedPads: { [string]: boolean },
	getCostFn: ((PadConfig.PadSpec) -> number)?,
	formatCashFn: ((number) -> string)?
)
	local greenFolder = plot.Folder:FindFirstChild("GreenPads") :: Folder?
	if not greenFolder then
		greenFolder = Instance.new("Folder")
		greenFolder.Name = "GreenPads"
		greenFolder.Parent = plot.Folder
	end

	for _, pad in ipairs(PadConfig.Pads) do
		local alreadyOwned = (not pad.Repeatable) and (unlockedPads[pad.Id] == true)
		local prereqMet = (pad.PrerequisitePad == nil) or (unlockedPads[pad.PrerequisitePad] == true)
		local existing = greenFolder:FindFirstChild(pad.Id) :: Part?

		if (not alreadyOwned) and prereqMet then
			local cost = if getCostFn then getCostFn(pad) else pad.Cost
			local costText = if cost <= 0 then "FREE!" else (if formatCashFn then formatCashFn(cost) else ("$" .. tostring(cost)))

			if not existing then
				local offset = pad.LocalOffset
				local padCF = plot.Origin * CFrame.new(offset[1], offset[2], offset[3])
				local color = if pad.Repeatable then Color3.fromRGB(245, 184, 65) else Color3.fromRGB(78, 228, 78)
				local part = createMarkerPart(pad.Id, Vector3.new(4.8, 0.45, 4.8), padCF, color, Enum.Material.Neon, greenFolder)
				part:SetAttribute("PlotIndex", plot.PlotIndex)
				part:SetAttribute("PadId", pad.Id)
				part:SetAttribute("PadKind", pad.Kind)
				part:SetAttribute("PadCost", cost)

				local padVisual = tryCloneAsset("Pad_GreenTycoonBase", "GreenPadBaseVisual", padCF * CFrame.new(0, -0.22, 0), part, "M")
				if padVisual then
					part.Transparency = 1
				end

				local bb = Instance.new("BillboardGui")
				bb.Name = "PadLabel"
				bb.Size = UDim2.fromOffset(170, 56)
				bb.StudsOffset = Vector3.new(0, 3.6, 0)
				bb.AlwaysOnTop = false
				bb.MaxDistance = 80
				bb.Parent = part

				local bg = Instance.new("Frame")
				bg.Size = UDim2.fromScale(1, 1)
				bg.BackgroundColor3 = Color3.fromRGB(255, 248, 238)
				bg.Parent = bb
				local corner = Instance.new("UICorner")
				corner.CornerRadius = UDim.new(0, 10)
				corner.Parent = bg
				local stroke = Instance.new("UIStroke")
				stroke.Color = Color3.fromRGB(30, 21, 20)
				stroke.Thickness = 2.5
				stroke.Parent = bg

				local titleLbl = Instance.new("TextLabel")
				titleLbl.Name = "Title"
				titleLbl.Size = UDim2.new(1, -8, 0.52, 0)
				titleLbl.Position = UDim2.fromOffset(4, 2)
				titleLbl.BackgroundTransparency = 1
				titleLbl.Font = Enum.Font.FredokaOne
				titleLbl.TextSize = 14
				titleLbl.TextColor3 = Color3.fromRGB(30, 21, 20)
				titleLbl.TextScaled = true
				titleLbl.Text = pad.DisplayName
				titleLbl.Parent = bg

				local priceLbl = Instance.new("TextLabel")
				priceLbl.Name = "Price"
				priceLbl.Size = UDim2.new(1, -8, 0.42, 0)
				priceLbl.Position = UDim2.new(0, 4, 0.54, 0)
				priceLbl.BackgroundTransparency = 1
				applyDisplayFont(priceLbl)
				priceLbl.TextSize = 16
				priceLbl.TextColor3 = Color3.fromRGB(40, 160, 40)
				priceLbl.Text = costText
				priceLbl.Parent = bg
			else
				existing:SetAttribute("PadCost", cost)
				local bb = existing:FindFirstChild("PadLabel")
				local priceLbl = if bb then bb:FindFirstChild("Price", true) :: TextLabel? else nil
				if priceLbl then
					priceLbl.Text = costText
				end
			end
		elseif existing then
			existing:Destroy()
		end
	end
end

function PlotService.UpdateCashierCash(userId: number, pendingCash: number)
	local plot = PlotService.GetPlotForUser(userId)
	if not plot or not plot.Folder then
		return
	end
	local cashPad = plot.Folder:FindFirstChild("CollectCashPad")
	local bb = if cashPad then cashPad:FindFirstChild("CashPadBillboard") else nil
	local lbl = if bb then bb:FindFirstChild("Label", true) :: TextLabel? else nil
	if lbl then
		lbl.Text = "COLLECT CASH\n" .. EconomyConfig.FormatCash(math.max(0, pendingCash))
	end
end

return PlotService
