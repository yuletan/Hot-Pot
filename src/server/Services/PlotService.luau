--!strict
-- 6-Plot Night-Market Street Ownership, Coordinate Anchors & Modular Zone Runtime Spawner
-- Matches Batch 1 World Geometry exactly:
--   Plots 1-3 on West (-X = -41 studs), Plots 4-6 on East (+X = +41 studs) along Z = -64, 0, +64 studs.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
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

-- Exact stud coordinates aligned with Batch 1 (batch1_world.py)
local PLOT_LAYOUT = {
	{ Index = 1, Side = -1, Pos = Vector3.new(-41, 0, -64) },
	{ Index = 2, Side = -1, Pos = Vector3.new(-41, 0, 0) },
	{ Index = 3, Side = -1, Pos = Vector3.new(-41, 0, 64) },
	{ Index = 4, Side = 1, Pos = Vector3.new(41, 0, -64) },
	{ Index = 5, Side = 1, Pos = Vector3.new(41, 0, 0) },
	{ Index = 6, Side = 1, Pos = Vector3.new(41, 0, 64) },
}

local function createMarkerPart(name: string, size: Vector3, cf: CFrame, color: Color3, material: Enum.Material, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cf
	part.Anchored = true
	part.CanCollide = false
	part.Color = color
	part.Material = material
	part.Parent = parent
	return part
end

function PlotService.Init()
	local rootFolder = Workspace:FindFirstChild("TycoonPlots") :: Folder?
	if not rootFolder then
		rootFolder = Instance.new("Folder")
		rootFolder.Name = "TycoonPlots"
		rootFolder.Parent = Workspace
	end

	for _, info in ipairs(PLOT_LAYOUT) do
		local yaw = if info.Side == 1 then 0 else math.pi
		local origin = CFrame.new(info.Pos) * CFrame.Angles(0, yaw, 0)

		local pFolder = Instance.new("Folder")
		pFolder.Name = "Plot_" .. tostring(info.Index)
		pFolder.Parent = rootFolder

		-- Key functional anchor CFrames relative to plot origin
		local cashierCF = origin * CFrame.new(-9.1, 0.5, -11.5)
		local rearDockCF = origin * CFrame.new(20.5, 0.5, 0)
		local dineHereCF = origin * CFrame.new(-25.0, 0.5, 6.5)
		local elevatorCF = origin * CFrame.new(-14.5, 0.5, -17.5)

		-- Spawn tactile glowing Collect Cash Pad, Rear Dock Pad, and [DINE HERE!] Customer Mode Pad
		local cashPad = createMarkerPart("CollectCashPad", Vector3.new(4.2, 0.4, 5.5), cashierCF, Color3.fromRGB(78, 228, 78), Enum.Material.Neon, pFolder)
		cashPad:SetAttribute("PlotIndex", info.Index)
		cashPad:SetAttribute("PadRole", "CollectCash")

		local dockPad = createMarkerPart("RearDockPickupPad", Vector3.new(5.5, 0.4, 10.0), rearDockCF, Color3.fromRGB(245, 184, 65), Enum.Material.Neon, pFolder)
		dockPad:SetAttribute("PlotIndex", info.Index)
		dockPad:SetAttribute("PadRole", "RearDock")

		local dinePad = createMarkerPart("DineHerePad", Vector3.new(3.6, 0.4, 5.2), dineHereCF, Color3.fromRGB(63, 216, 245), Enum.Material.Neon, pFolder)
		dinePad:SetAttribute("PlotIndex", info.Index)
		dinePad:SetAttribute("PadRole", "DineHere")

		plots[info.Index] = {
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
	end

	-- Teleport Home remote (from More/Settings modal)
	Remotes.GetEvent(Remotes.Events.RequestTeleportHome).OnServerEvent:Connect(function(player: Player)
		local plot = PlotService.GetPlotForUser(player.UserId)
		if not plot then
			return
		end
		local char = player.Character
		if char and char.PrimaryPart then
			local spawnCF = plot.Origin * CFrame.new(-24, 3.5, 0)
			char:PivotTo(spawnCF)
		end
	end)
end

function PlotService.AssignPlot(player: Player): PlotRecord?
	if userIdToPlot[player.UserId] then
		return plots[userIdToPlot[player.UserId]]
	end
	for i = 1, 6 do
		if plots[i] and plots[i].OwnerUserId == nil then
			plots[i].OwnerUserId = player.UserId
			userIdToPlot[player.UserId] = i
			plots[i].Folder:SetAttribute("OwnerUserId", player.UserId)
			plots[i].Folder:SetAttribute("OwnerName", player.DisplayName)
			return plots[i]
		end
	end
	return nil
end

function PlotService.ReleasePlot(userId: number)
	local idx = userIdToPlot[userId]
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

-- Spawns visual placeholder or cloned Studio Asset (from ReplicatedStorage.ModelAssets if imported)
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
	local worldCF = plot.Origin * CFrame.new(offset[1], offset[2], offset[3])

	-- Prefer imported Blender GLB/FBX Model inside ReplicatedStorage.ModelAssets if present!
	local assetFolder = ReplicatedStorage:FindFirstChild("ModelAssets")
	local template = if assetFolder and padSpec.ModelAsset then assetFolder:FindFirstChild(padSpec.ModelAsset) else nil
	if template and template:IsA("Model") then
		local clone = template:Clone()
		clone.Name = padSpec.Id
		clone:PivotTo(worldCF)
		clone.Parent = unlocks
		return
	end

	-- Clean fallback block so Rojo build works immediately even before Studio GLB import
	local marker = Instance.new("Part")
	marker.Name = padSpec.Id
	marker.Anchored = true
	marker.Size = if padSpec.Kind == "Table" then Vector3.new(5.4, 3.2, 5.4) else Vector3.new(6, 4, 6)
	marker.CFrame = worldCF * CFrame.new(0, marker.Size.Y * 0.5, 0)
	marker.Color = Color3.fromRGB(139, 30, 20)
	marker.Material = Enum.Material.SmoothPlastic
	marker:SetAttribute("DisplayName", padSpec.DisplayName)
	marker:SetAttribute("ModelAsset", padSpec.ModelAsset or "")
	marker.Parent = unlocks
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
				priceLbl.Font = Enum.Font.FredokaOne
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

return PlotService
