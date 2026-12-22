--!strict
-- Client-Side Supplier Vehicle & Rear Dock Conveyor Animator (TRAP 2 & 3 Compliant)
-- Animates capped rendered vehicles (<= 10 per plot) smoothly via CFrame spline interpolation
-- along the 4 flanking logistics lanes (Road, Canal, Air, Orbital) + visible 10x crate labels.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local SupplierConfig = require(Shared.Config.SupplierConfig)
local Remotes = require(Shared.Net.Remotes)

type FleetVisual = {
	Part: BasePart,
	Lane: string,
	Side: number,
	PlotZ: number,
	Phase: number,
	Speed: number,
}

local VisualFleetController = {}

local fleetFolder: Folder
local activeByPlot: { [number]: { FleetVisual } } = {}
local lowFXMode = false

local LANE_OFFSETS = {
	Road = { X = 74, Y = 1.6, Span = 95 },
	Canal = { X = 104, Y = -1.2, Span = 110 },
	Air = { X = 142, Y = 22.0, Span = 125 },
	Orbital = { X = 184, Y = 34.0, Span = 48 },
}

local PLOT_META = {
	[1] = { Side = -1, Z = -64 },
	[2] = { Side = -1, Z = 0 },
	[3] = { Side = -1, Z = 64 },
	[4] = { Side = 1, Z = -64 },
	[5] = { Side = 1, Z = 0 },
	[6] = { Side = 1, Z = 64 },
}

local function clearPlotFleet(plotIndex: number)
	local list = activeByPlot[plotIndex]
	if list then
		for _, v in ipairs(list) do
			if v.Part and v.Part.Parent then
				v.Part:Destroy()
			end
		end
	end
	activeByPlot[plotIndex] = {}
end

local function createVehicleProxy(modelName: string, labelText: string, tier: number): BasePart
	local p = Instance.new("Part")
	p.Name = modelName
	p.Anchored = true
	p.CanCollide = false
	local scale = 1.0 + math.min(2.2, (tier - 1) * 0.18)
	p.Size = Vector3.new(2.6 * scale, 1.8 * scale, 4.2 * scale)
	p.Color = if tier >= 13
		then Color3.fromHex("7E3AF2")
		elseif tier >= 11 then Color3.fromHex("DCE3EB")
		elseif tier >= 8 then Color3.fromHex("1F3A52")
		else Color3.fromHex("8B1E14")
	p.Material = Enum.Material.SmoothPlastic
	p.Parent = fleetFolder

	-- Floating 10x Supply Amount Label (+10 .. +10T)
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(92, 30)
	bb.StudsOffset = Vector3.new(0, 2.4 * scale, 0)
	bb.AlwaysOnTop = false
	bb.Parent = p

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

	return p
end

function VisualFleetController.SetLowFX(enabled: boolean)
	lowFXMode = enabled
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

		local vehicles = snap.Vehicles or {}
		local targetCount = math.min(#vehicles, if lowFXMode then 5 else SupplierConfig.MAX_VISUAL_VEHICLES_PER_PLOT)
		local existing = activeByPlot[snap.PlotIndex]
		if existing and #existing == targetCount then
			return -- Avoid respawning identical visual fleet every second
		end

		clearPlotFleet(snap.PlotIndex)
		local list = activeByPlot[snap.PlotIndex]
		for i = 1, targetCount do
			local vSpec = vehicles[i]
			local proxy = createVehicleProxy(vSpec.ModelName, vSpec.SuppliesLabel, vSpec.Tier)
			table.insert(list, {
				Part = proxy,
				Lane = vSpec.Lane,
				Side = meta.Side,
				PlotZ = meta.Z,
				Phase = (i - 1) / math.max(1, targetCount),
				Speed = if vSpec.Lane == "Air" then 0.24 elseif vSpec.Lane == "Orbital" then 0.18 else 0.14,
			})
		end
	end)

	-- Smooth client-only CFrame waypoint interpolation across all 4 logistics lanes
	RunService.RenderStepped:Connect(function(dt: number)
		for _, list in pairs(activeByPlot) do
			for _, v in ipairs(list) do
				v.Phase = (v.Phase + dt * v.Speed) % 1.0
				local lane = LANE_OFFSETS[v.Lane] or LANE_OFFSETS.Road
				local x = v.Side * lane.X
				local z = v.PlotZ + (v.Phase - 0.5) * lane.Span
				local y = lane.Y
				if v.Lane == "Orbital" then
					-- Gentle hover bobbing over Orbital Beam Pad
					local ang = v.Phase * math.pi * 2
					x = v.Side * lane.X + math.cos(ang) * 8
					z = v.PlotZ + math.sin(ang) * 8
					y = lane.Y + math.sin(ang * 2) * 1.4
					v.Part.CFrame = CFrame.new(x, y, z) * CFrame.Angles(0, ang, 0)
				else
					v.Part.CFrame = CFrame.new(x, y, z)
				end
			end
		end
	end)
end

return VisualFleetController
