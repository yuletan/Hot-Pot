--!strict
-- Client-Side Supplier Vehicle & Rear Dock Crate Animator (TRAPS 2 & 3 Compliant)
-- Aligned 1:1 with Batch E world_manifest.json logistics lanes:
--   Road    (Lv 1-7):  X = ±74.0,   Y = 0.0
--   Canal   (Lv 8-10): X = ±104.5,  Y = -2.2
--   Air     (Lv 11-12): X = ±128.75, Y = 10.0 (climbs toward +Z)
--   Orbital (Lv 13):   X = ±149.6,  Y = 22.0 hover over Y = 14.09 pad
-- Resolves Batch D vehicles (Veh_01..Veh_13) & Batch C Golden Crate (Prop_SupplyCrate_Gold2x) via 4-LOD AssetCatalog.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local AssetCatalog = require(Shared.Config.AssetCatalog)
local SupplierConfig = require(Shared.Config.SupplierConfig)
local Remotes = require(Shared.Net.Remotes)

type FleetVisual = {
	Root: Instance, -- Model or BasePart
	IsModel: boolean,
	HalfHeight: number,
	Lane: string,
	Side: number,
	PlotZ: number,
	Phase: number,
	Speed: number,
}

local VisualFleetController = {}

local fleetFolder: Folder
local activeByPlot: { [number]: { FleetVisual } } = {}
local lastSignatureByPlot: { [number]: string } = {}
local goldenCrateByPlot: { [number]: Instance } = {}
local lowFXMode = false
local isTouchOnly = UserInputService.TouchEnabled and (not UserInputService.KeyboardEnabled)

-- Exact stud coordinates from assets/ai_batches/batch_e/exports/batch_e/world_manifest.json
local LANE_OFFSETS = {
	Road = { X = 74.0, Y = 0.0, Span = 76 },
	Canal = { X = 104.5, Y = -2.2, Span = 88 },
	Air = { X = 128.75, Y = 10.5, Span = 110 },
	Orbital = { X = 149.6, Y = 22.0, Span = 40 },
}

local PLOT_META = {
	[1] = { Side = -1, Z = -64 },
	[2] = { Side = -1, Z = 0 },
	[3] = { Side = -1, Z = 64 },
	[4] = { Side = 1, Z = -64 },
	[5] = { Side = 1, Z = 0 },
	[6] = { Side = 1, Z = 64 },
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
	txt.Font = Enum.Font.GothamBlack
	txt.TextColor3 = Color3.fromHex("F5B841")
	txt.TextScaled = true
	txt.Text = labelText
	txt.Parent = bb

	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 8)
	corner.Parent = txt
end

local function spawnVehicleVisual(modelName: string, labelText: string): (Instance, boolean, number)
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
		clone.Parent = fleetFolder
		local labelTarget: Instance = clone.PrimaryPart or clone:FindFirstChildWhichIsA("BasePart", true) or clone
		attachSupplyLabel(labelTarget, labelText, height + 1.8)
		return clone, true, 0
	end

	-- Clean AssetCatalog-sized fallback proxy when running before Studio GLB import
	local p = Instance.new("Part")
	p.Name = modelName
	p.Anchored = true
	p.CanCollide = false
	local sz = if entry then Vector3.new(entry.SizeStuds[1], entry.SizeStuds[2], entry.SizeStuds[3]) else Vector3.new(4, 3, 7)
	p.Size = sz
	p.Color = if entry then Color3.fromHex(entry.FallbackColorHex) else Color3.fromHex("8B1E14")
	p.Material = Enum.Material.SmoothPlastic
	p.Parent = fleetFolder
	attachSupplyLabel(p, labelText, sz.Y * 0.65 + 1.5)
	return p, false, sz.Y * 0.5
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
	local dockWorldCF = CFrame.new(meta.Side * 61.5, 0.25, meta.Z + 2.5)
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
		-- Force LOD refresh on next FleetSnapshot tick
		for plotIndex in pairs(lastSignatureByPlot) do
			lastSignatureByPlot[plotIndex] = ""
		end
	end
end

function VisualFleetController.Init()
	fleetFolder = Instance.new("Folder")
	fleetFolder.Name = "ClientVisualFleet"
	fleetFolder.Parent = Workspace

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
			return -- Avoid respawning identical visual fleet every second
		end

		clearPlotFleet(snap.PlotIndex)
		lastSignatureByPlot[snap.PlotIndex] = sig
		local list = activeByPlot[snap.PlotIndex]
		for i = 1, targetCount do
			local vSpec = vehicles[i]
			local rootInst, isModel, halfH = spawnVehicleVisual(vSpec.ModelName, vSpec.SuppliesLabel)
			table.insert(list, {
				Root = rootInst,
				IsModel = isModel,
				HalfHeight = halfH,
				Lane = vSpec.Lane,
				Side = meta.Side,
				PlotZ = meta.Z,
				Phase = (i - 1) / math.max(1, targetCount),
				Speed = if vSpec.Lane == "Air" then 0.22 elseif vSpec.Lane == "Orbital" then 0.16 else 0.13,
			})
		end
	end)

	-- Smooth client-only CFrame waypoint interpolation across all 4 Batch E logistics lanes
	RunService.RenderStepped:Connect(function(dt: number)
		for _, list in pairs(activeByPlot) do
			for _, v in ipairs(list) do
				v.Phase = (v.Phase + dt * v.Speed) % 1.0
				local lane = LANE_OFFSETS[v.Lane] or LANE_OFFSETS.Road
				local x = v.Side * lane.X
				local z = v.PlotZ + (v.Phase - 0.5) * lane.Span
				local y = lane.Y + v.HalfHeight
				local targetCF: CFrame

				if v.Lane == "Orbital" then
					-- Gentle hover orbit directly over the plot's Orbital Pad at X = ±149.6
					local ang = v.Phase * math.pi * 2
					x = v.Side * lane.X + math.cos(ang) * 5.0
					z = v.PlotZ + math.sin(ang) * 5.0
					y = lane.Y + v.HalfHeight + math.sin(ang * 2) * 1.6
					targetCF = CFrame.new(x, y, z) * CFrame.Angles(0, ang, 0)
				elseif v.Lane == "Air" then
					-- Runway roll + smooth climb toward +Z matching world_manifest.json Air lane
					local climb = if v.Phase > 0.65 then ((v.Phase - 0.65) / 0.35) * 14.0 else 0
					targetCF = CFrame.new(x, y + climb, z)
				else
					targetCF = CFrame.new(x, y, z)
				end

				if v.IsModel then
					(v.Root :: Model):PivotTo(targetCF)
				else
					(v.Root :: BasePart).CFrame = targetCF
				end
			end
		end
	end)
end

return VisualFleetController
