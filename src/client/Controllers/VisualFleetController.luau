--!strict
-- Client-Side Supplier Vehicle, Modified-B1 Front->Alley->Rear Splines & Ambient Street Traffic (TRAPS 2 & 3 Compliant)
-- Aligned 1:1 with v2.2 72 × 60 plots (centers X = ±53, Z = -72 / 0 / +72; 12-stud alleys at Z = ±36; rear edge |X| = 89):
--   * Veh_01..03 (Modified B1): Cruise one-way front Yu Garden road (Env_Road_20), turn through 12-stud alley Z = ±36, unload at rear dock |X| = 89.
--   * Veh_04..13: Rear logistics corridor shifted +24 studs outward (Road = ±98.0, Canal = ±128.5, Air = ±152.75, Orbital = ±173.6).
--   * Ambient traffic (Veh_AmbientCar taxis + Veh_DeliveryScooter): 2-3 Low/Mobile, 5-6 High/PC, muted colours, zero collision.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AssetCatalog = require(Shared.Config.AssetCatalog)
local SupplierConfig = require(Shared.Config.SupplierConfig)
local Remotes = require(Shared.Net.Remotes)

type FleetVisual = {
	Root: Instance,
	IsModel: boolean,
	HalfHeight: number,
	Tier: number,
	Lane: string,
	Side: number,
	PlotZ: number,
	AlleyZ: number,
	Phase: number,
	Speed: number,
}

type AmbientTrafficUnit = {
	Root: Instance,
	IsModel: boolean,
	HalfHeight: number,
	LaneX: number,
	PosZ: number,
	DirZ: number,
	Speed: number,
}

local VisualFleetController = {}

local fleetFolder: Folder
local ambientFolder: Folder
local activeByPlot: { [number]: { FleetVisual } } = {}
local lastSignatureByPlot: { [number]: string } = {}
local goldenCrateByPlot: { [number]: Instance } = {}
local ambientUnits: { AmbientTrafficUnit } = {}
local lowFXMode = false
local isTouchOnly = UserInputService.TouchEnabled and (not UserInputService.KeyboardEnabled)

-- Shifted +24 studs outward from v1.0 for 72 × 60 plots (rear edge |X| = 89.0, RearGate at |X| = 89.5)
local LANE_OFFSETS = {
	Road = { X = 98.0, Y = 0.0, Span = 84 },
	Canal = { X = 128.5, Y = -2.2, Span = 96 },
	Air = { X = 152.75, Y = 10.5, Span = 116 },
	Orbital = { X = 173.6, Y = 22.0, Span = 44 },
}

-- v2.2 plot centers + nearest 12-stud Modified-B1 alley Z
local PLOT_META = {
	[1] = { Side = -1, Z = -72, AlleyZ = -36 },
	[2] = { Side = -1, Z = 0, AlleyZ = -36 },
	[3] = { Side = -1, Z = 72, AlleyZ = 36 },
	[4] = { Side = 1, Z = -72, AlleyZ = -36 },
	[5] = { Side = 1, Z = 0, AlleyZ = 36 },
	[6] = { Side = 1, Z = 72, AlleyZ = 36 },
}

local function currentLOD(): AssetCatalog.LODTier
	return AssetCatalog.GetPreferredLOD(lowFXMode, isTouchOnly)
end

local function clearPlotFleet(plotIndex: number)
	local list = activeByPlot[plotIndex]
	if list then
		for _, v in ipairs(list) do
			if v.Root and v.Root.Parent then
				v.Root:Destroy()
			end
		end
	end
	activeByPlot[plotIndex] = {}
	lastSignatureByPlot[plotIndex] = ""
end

local function attachSupplyLabel(adornee: Instance, labelText: string, offsetY: number)
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(92, 30)
	bb.StudsOffset = Vector3.new(0, offsetY, 0)
	bb.AlwaysOnTop = false
	bb.MaxDistance = 140
	bb.Parent = adornee

	local txt = Instance.new("TextLabel")
	txt.Size = UDim2.fromScale(1, 1)
	txt.BackgroundColor3 = Color3.fromHex("8B1E14")
	txt.FontFace = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.ExtraBold)
	txt.TextColor3 = Color3.fromHex("F5B841")
	txt.TextScaled = true
	txt.Text = labelText
	txt.Parent = bb

	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 8)
	corner.Parent = txt
end

local function spawnVehicleVisual(modelName: string, labelText: string?, parentFolder: Folder): (Instance, boolean, number)
	local entry = AssetCatalog.Get(modelName)
	local height = if entry then entry.SizeStuds[2] else 3.6
	local assetFolder = ReplicatedStorage:FindFirstChild("ModelAssets")
	local template = AssetCatalog.FindTemplate(assetFolder, modelName, currentLOD())

	if template and template:IsA("Model") then
		local clone = template:Clone()
		clone.Name = modelName
		for _, desc in ipairs(clone:GetDescendants()) do
			if desc:IsA("BasePart") then
				desc.Anchored = true
				desc.CanCollide = false
			end
		end
		clone.Parent = parentFolder
		if labelText then
			local labelTarget: Instance = clone.PrimaryPart or clone:FindFirstChildWhichIsA("BasePart", true) or clone
			attachSupplyLabel(labelTarget, labelText, height + 1.8)
		end
		return clone, true, 0
	end

	local p = Instance.new("Part")
	p.Name = modelName
	p.Anchored = true
	p.CanCollide = false
	local sz = if entry then Vector3.new(entry.SizeStuds[1], entry.SizeStuds[2], entry.SizeStuds[3]) else Vector3.new(4, 3, 7)
	p.Size = sz
	p.Color = if entry then Color3.fromHex(entry.FallbackColorHex) else Color3.fromHex("8B1E14")
	p.Material = Enum.Material.SmoothPlastic
	p.Parent = parentFolder
	if labelText then
		attachSupplyLabel(p, labelText, sz.Y * 0.65 + 1.5)
	end
	return p, false, sz.Y * 0.5
end

-- Modified-B1 polyline waypoint evaluator for Veh_01..03 (front road -> 12-stud alley -> rear dock -> return)
local function evalModifiedB1(phase: number, side: number, plotZ: number, alleyZ: number, y: number): (Vector3, number)
	local pts = {
		Vector3.new(side * 4.5, y, plotZ - 42),
		Vector3.new(side * 4.5, y, alleyZ),
		Vector3.new(side * 96.0, y, alleyZ),
		Vector3.new(side * 96.0, y, plotZ),
		Vector3.new(side * 96.0, y, alleyZ),
		Vector3.new(side * 4.5, y, alleyZ),
		Vector3.new(side * 4.5, y, plotZ + 42),
	}
	local segs = #pts - 1
	local f = math.clamp(phase, 0, 0.9999) * segs
	local idx = math.floor(f) + 1
	local alpha = f - math.floor(f)
	local a = pts[idx]
	local b = pts[idx + 1]
	local pos = a:Lerp(b, alpha)
	local dir = b - a
	local yaw = if dir.Magnitude > 0.01 then math.atan2(-dir.X, -dir.Z) else 0
	return pos, yaw
end

local function rebuildAmbientTraffic()
	for _, u in ipairs(ambientUnits) do
		if u.Root and u.Root.Parent then
			u.Root:Destroy()
		end
	end
	ambientUnits = {}
	if not ambientFolder then
		return
	end
	-- Claude v2.1 budget: 2-3 muted ambient vehicles on Low/Mobile, 5-6 on High/PC
	local count = if (lowFXMode or isTouchOnly) then 3 else 6
	for i = 1, count do
		local isScooter = (i % 2 == 0)
		local modelId = if isScooter then "Veh_DeliveryScooter" else "Veh_AmbientCar"
		local inst, isModel, halfH = spawnVehicleVisual(modelId, nil, ambientFolder)
		table.insert(ambientUnits, {
			Root = inst,
			IsModel = isModel,
			HalfHeight = halfH,
			LaneX = if isScooter then -3.5 else 3.2,
			PosZ = -104 + (i - 1) * (208 / count),
			DirZ = 1, -- One-way traffic down Yu Garden road
			Speed = if isScooter then 17.5 else 13.5,
		})
	end
end

local function updateGoldenCrateVisual(plotIndex: number, showGolden: boolean)
	local existing = goldenCrateByPlot[plotIndex]
	if not showGolden then
		if existing and existing.Parent then
			existing:Destroy()
		end
		goldenCrateByPlot[plotIndex] = nil
		return
	end
	if existing and existing.Parent then
		return
	end

	local meta = PLOT_META[plotIndex]
	if not meta then
		return
	end
	-- Rear dock moved outward to plot-local (+32.5, 0.5, 0) -> world |X| = 85.5
	local dockWorldCF = CFrame.new(meta.Side * 85.5, 0.25, meta.Z + 2.5)
	local assetFolder = ReplicatedStorage:FindFirstChild("ModelAssets")
	local template = AssetCatalog.FindTemplate(assetFolder, "Prop_SupplyCrate_Gold2x", currentLOD())
	if template and template:IsA("Model") then
		local clone = template:Clone()
		clone.Name = "GoldenParcel_Plot" .. tostring(plotIndex)
		for _, desc in ipairs(clone:GetDescendants()) do
			if desc:IsA("BasePart") then
				desc.Anchored = true
				desc.CanCollide = false
			end
		end
		clone:PivotTo(dockWorldCF)
		clone.Parent = fleetFolder
		goldenCrateByPlot[plotIndex] = clone
		return
	end

	local crate = Instance.new("Part")
	crate.Name = "GoldenParcel_Plot" .. tostring(plotIndex)
	crate.Size = Vector3.new(3.4, 3.8, 3.4)
	crate.CFrame = dockWorldCF * CFrame.new(0, 1.9, 0)
	crate.Anchored = true
	crate.CanCollide = false
	crate.Color = Color3.fromHex("F5B841")
	crate.Material = Enum.Material.Neon
	crate.Parent = fleetFolder
	attachSupplyLabel(crate, "2x GOLDEN PARCEL!", 2.8)
	goldenCrateByPlot[plotIndex] = crate
end

function VisualFleetController.SetLowFX(enabled: boolean)
	if lowFXMode ~= enabled then
		lowFXMode = enabled
		for plotIndex in pairs(lastSignatureByPlot) do
			lastSignatureByPlot[plotIndex] = ""
		end
		rebuildAmbientTraffic()
	end
end

function VisualFleetController.Init()
	fleetFolder = Instance.new("Folder")
	fleetFolder.Name = "ClientVisualFleet"
	fleetFolder.Parent = Workspace

	ambientFolder = Instance.new("Folder")
	ambientFolder.Name = "ClientAmbientTraffic"
	ambientFolder.Parent = Workspace

	rebuildAmbientTraffic()

	Remotes.GetEvent(Remotes.Events.FleetSnapshot).OnClientEvent:Connect(function(snap: any)
		if type(snap) ~= "table" or type(snap.PlotIndex) ~= "number" then
			return
		end
		local meta = PLOT_META[snap.PlotIndex]
		if not meta then
			return
		end

		updateGoldenCrateVisual(snap.PlotIndex, snap.HasGoldenParcel == true)

		local vehicles = snap.Vehicles or {}
		local targetCount = math.min(#vehicles, if lowFXMode then 5 else SupplierConfig.MAX_VISUAL_VEHICLES_PER_PLOT)
		local sigParts = { currentLOD(), tostring(targetCount) }
		for i = 1, targetCount do
			table.insert(sigParts, tostring(vehicles[i].ModelName))
		end
		local sig = table.concat(sigParts, "|")
		if lastSignatureByPlot[snap.PlotIndex] == sig then
			return
		end

		clearPlotFleet(snap.PlotIndex)
		lastSignatureByPlot[snap.PlotIndex] = sig
		local list = activeByPlot[snap.PlotIndex]
		for i = 1, targetCount do
			local vSpec = vehicles[i]
			local rootInst, isModel, halfH = spawnVehicleVisual(vSpec.ModelName, vSpec.SuppliesLabel, fleetFolder)
			table.insert(list, {
				Root = rootInst,
				IsModel = isModel,
				HalfHeight = halfH,
				Tier = vSpec.Tier or 1,
				Lane = vSpec.Lane,
				Side = meta.Side,
				PlotZ = meta.Z,
				AlleyZ = meta.AlleyZ,
				Phase = (i - 1) / math.max(1, targetCount),
				Speed = if vSpec.Lane == "Air" then 0.22 elseif vSpec.Lane == "Orbital" then 0.16 elseif (vSpec.Tier or 1) <= 3 then 0.09 else 0.13,
			})
		end
	end)

	RunService.RenderStepped:Connect(function(dt: number)
		-- 1. Player Supplier Fleet (Modified B1 front->alley->rear for Veh_01..03; +24 shifted rear corridor for Veh_04..13)
		for _, list in pairs(activeByPlot) do
			for _, v in ipairs(list) do
				v.Phase = (v.Phase + dt * v.Speed) % 1.0
				local targetCF: CFrame

				if v.Tier <= 3 and v.Lane == "Road" then
					local pos, yaw = evalModifiedB1(v.Phase, v.Side, v.PlotZ, v.AlleyZ, v.HalfHeight)
					targetCF = CFrame.new(pos) * CFrame.Angles(0, yaw, 0)
				else
					local lane = LANE_OFFSETS[v.Lane] or LANE_OFFSETS.Road
					local x = v.Side * lane.X
					local z = v.PlotZ + (v.Phase - 0.5) * lane.Span
					local y = lane.Y + v.HalfHeight

					if v.Lane == "Orbital" then
						local ang = v.Phase * math.pi * 2
						x = v.Side * lane.X + math.cos(ang) * 5.0
						z = v.PlotZ + math.sin(ang) * 5.0
						y = lane.Y + v.HalfHeight + math.sin(ang * 2) * 1.6
						targetCF = CFrame.new(x, y, z) * CFrame.Angles(0, ang, 0)
					elseif v.Lane == "Air" then
						local climb = if v.Phase > 0.65 then ((v.Phase - 0.65) / 0.35) * 14.0 else 0
						targetCF = CFrame.new(x, y + climb, z)
					else
						targetCF = CFrame.new(x, y, z)
					end
				end

				if v.IsModel then
					(v.Root :: Model):PivotTo(targetCF)
				else
					(v.Root :: BasePart).CFrame = targetCF
				end
			end
		end

		-- 2. Muted One-Way Ambient Street Traffic (Veh_AmbientCar & Veh_DeliveryScooter)
		for _, u in ipairs(ambientUnits) do
			u.PosZ += u.DirZ * u.Speed * dt
			if u.PosZ > 108 then
				u.PosZ = -108
			end
			local cf = CFrame.new(u.LaneX, u.HalfHeight, u.PosZ) * CFrame.Angles(0, math.pi, 0)
			if u.IsModel then
				(u.Root :: Model):PivotTo(cf)
			else
				(u.Root :: BasePart).CFrame = cf
			end
		end
	end)
end

return VisualFleetController
