--!strict
-- Client Camera Zone Wall-Hide Rules (Claude v2.1/v2.2 Spec), Proximity Auto-Open Doors & Spinning Lazy Susan
-- * Outside a plot: all walls & floors stay opaque (LocalTransparencyModifier = 0).
-- * Inside a plot on floor N: hides all geometry with FloorNum > N (and full 1.0 hide on Mobile/Low-FX).
-- * Inside a Baojian (R1-R4) or Floor 3 Water Pavilion (0.8-stud door hysteresis): hides camera-facing walls only.
-- * Smoothly opens Leaf_Left/Leaf_Right (Screen_LatticeSlidingDoor_v2) and Door_Left/Door_Right (Pav_DoorSet_8).
-- * Continuously spins LazySusan_Ring sub-mesh inside Table_LazySusanBanquet_v2.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local CameraDirectorController = require(script.Parent.CameraDirectorController)

local CameraZoneController = {}

local HYSTERESIS = 0.8
local DOOR_OPEN_DIST = 9.5
local LAZY_SUSAN_SPEED_RAD = 0.35

local isMobile = UserInputService.TouchEnabled and (not UserInputService.KeyboardEnabled)
local lowFXMode = false
local activePlotIndex: number? = nil
local activeZone: string? = nil

-- Exact v2.2 plot centers (72 × 60 studs: X in [-36, +36], Z in [-30, +30])
local PLOT_LAYOUT = {
	[1] = { Side = -1, Pos = Vector3.new(-53, 0, -72) },
	[2] = { Side = -1, Pos = Vector3.new(-53, 0, 0) },
	[3] = { Side = -1, Pos = Vector3.new(-53, 0, 72) },
	[4] = { Side = 1, Pos = Vector3.new(53, 0, -72) },
	[5] = { Side = 1, Pos = Vector3.new(53, 0, 0) },
	[6] = { Side = 1, Pos = Vector3.new(53, 0, 72) },
}

-- Plot-local zone AABBs matching v22_layout.json (10.0-stud walls)
local ROOM_BOUNDS = {
	{ Zone = "R1", Floor = 2, MinX = -21.5, MaxX = 0.5, MinZ = -28.7, MaxZ = -6.7 },
	{ Zone = "R2", Floor = 2, MinX = 0.5, MaxX = 22.5, MinZ = -28.7, MaxZ = -6.7 },
	{ Zone = "R3", Floor = 2, MinX = -21.5, MaxX = 0.5, MinZ = 6.7, MaxZ = 28.7 },
	{ Zone = "R4", Floor = 2, MinX = 0.5, MaxX = 22.5, MinZ = 6.7, MaxZ = 28.7 },
	{ Zone = "Pavilion", Floor = 3, MinX = 5.0, MaxX = 29.0, MinZ = -11.0, MaxZ = 11.0 },
}

type DoorAnimState = {
	Inst: Instance,
	Role: string,
	LeftPart: BasePart?,
	RightPart: BasePart?,
	LeftBase: CFrame?,
	RightBase: CFrame?,
	OpenAlpha: number,
}

local doorStates: { [Instance]: DoorAnimState } = {}
local lazySusans: { [BasePart]: CFrame } = {}
local scanTimer = 0

function CameraZoneController.SetLowFX(enabled: boolean)
	lowFXMode = enabled
end

function CameraZoneController.SetMyPlotIndex(plotIdx: number?)
	-- Keep tracking all plots; active plot is detected dynamically from player world position
	local _ = plotIdx
end

local function worldToPlotLocal(plotIdx: number, worldPos: Vector3): Vector3
	local info = PLOT_LAYOUT[plotIdx]
	local yaw = if info.Side == 1 then 0 else math.pi
	local origin = CFrame.new(info.Pos) * CFrame.Angles(0, yaw, 0)
	return origin:PointToObjectSpace(worldPos)
end

local function detectPlayerPlotAndFloor(worldPos: Vector3): (number?, number, string?)
	for idx, info in pairs(PLOT_LAYOUT) do
		local lp = worldToPlotLocal(idx, worldPos)
		if math.abs(lp.X) <= 36.5 and math.abs(lp.Z) <= 30.5 then
			local fl = if lp.Y >= 25.0 then 3 elseif lp.Y >= 11.0 then 2 else 1
			local foundZone: string? = nil
			for _, rb in ipairs(ROOM_BOUNDS) do
				if rb.Floor == fl then
					local pad = if activeZone == rb.Zone then HYSTERESIS else -HYSTERESIS * 0.25
					if lp.X >= (rb.MinX - pad) and lp.X <= (rb.MaxX + pad) and lp.Z >= (rb.MinZ - pad) and lp.Z <= (rb.MaxZ + pad) then
						foundZone = rb.Zone
						break
					end
				end
			end
			return idx, fl, foundZone
		end
	end
	return nil, 1, nil
end

local function setModelTransparency(inst: Instance, alpha: number)
	if inst:IsA("BasePart") then
		if not inst:GetAttribute("IsCameraCollider") then
			inst.LocalTransparencyModifier = alpha
		end
	else
		for _, desc in ipairs(inst:GetDescendants()) do
			if desc:IsA("BasePart") and not desc:GetAttribute("IsCameraCollider") then
				desc.LocalTransparencyModifier = alpha
			end
		end
	end
end

local function scanAnimatedSubMeshes()
	local plotsFolder = Workspace:FindFirstChild("TycoonPlots")
	if not plotsFolder then
		return
	end
	for _, desc in ipairs(plotsFolder:GetDescendants()) do
		local role = desc:GetAttribute("AnimatedRole")
		if role == "LazySusan" then
			local ring = if desc:IsA("Model") then desc:FindFirstChild("LazySusan_Ring", true) else nil
			if ring and ring:IsA("BasePart") and not lazySusans[ring] then
				lazySusans[ring] = ring.CFrame
			end
		elseif (role == "SlidingDoor" or role == "PavDoor") and not doorStates[desc] then
			local leftName = if role == "SlidingDoor" then "Leaf_Left" else "Door_Left"
			local rightName = if role == "SlidingDoor" then "Leaf_Right" else "Door_Right"
			local leftP = if desc:IsA("Model") then desc:FindFirstChild(leftName, true) :: BasePart? else nil
			local rightP = if desc:IsA("Model") then desc:FindFirstChild(rightName, true) :: BasePart? else nil
			doorStates[desc] = {
				Inst = desc,
				Role = role,
				LeftPart = leftP,
				RightPart = rightP,
				LeftBase = if leftP then leftP.CFrame else nil,
				RightBase = if rightP then rightP.CFrame else nil,
				OpenAlpha = 0,
			}
		end
	end
end

local function updateWallVisibility(plotIdx: number?, currentFloor: number, currentZone: string?, camPos: Vector3)
	local plotsFolder = Workspace:FindFirstChild("TycoonPlots")
	if not plotsFolder then
		return
	end
	local hideAlpha = if (isMobile or lowFXMode) then 1.0 else 0.92

	for _, plotFolder in ipairs(plotsFolder:GetChildren()) do
		local idx = tonumber(string.match(plotFolder.Name, "%d+"))
		local unlocks = plotFolder:FindFirstChild("UnlockedAssets")
		if not idx or not unlocks then
			continue
		end
		local info = PLOT_LAYOUT[idx]
		local yaw = if info and info.Side == 1 then 0 else math.pi
		local rotOnly = CFrame.Angles(0, yaw, 0)

		for _, asm in ipairs(unlocks:GetChildren()) do
			for _, obj in ipairs(asm:GetChildren()) do
				local flAttr = obj:GetAttribute("FloorNum") :: number?
				local zoneAttr = obj:GetAttribute("CameraZone") :: string?

				if idx ~= plotIdx then
					-- Outside this plot: keep everything opaque!
					if flAttr or zoneAttr then
						setModelTransparency(obj, 0)
					end
				else
					-- Inside this plot:
					if flAttr and flAttr > currentFloor then
						setModelTransparency(obj, hideAlpha)
					elseif zoneAttr and zoneAttr == currentZone then
						local nx = obj:GetAttribute("WallNormalX") :: number?
						local nz = obj:GetAttribute("WallNormalZ") :: number?
						if nx and nz then
							local pos = if obj:IsA("BasePart") then obj.Position elseif obj:IsA("Model") then obj:GetPivot().Position else Vector3.zero
							local worldNormal = rotOnly:VectorToWorldSpace(Vector3.new(nx, 0, nz)).Unit
							local toCam = (camPos - pos)
							local horiz = Vector3.new(toCam.X, 0, toCam.Z)
							if horiz.Magnitude > 0.1 and worldNormal:Dot(horiz.Unit) > 0.15 then
								setModelTransparency(obj, hideAlpha)
							else
								setModelTransparency(obj, 0)
							end
						elseif obj:GetAttribute("AssetId") == "Pav_RoofDoubleEave" or obj:GetAttribute("AssetId") == "Light_ImperialChandelier" then
							setModelTransparency(obj, hideAlpha)
						else
							setModelTransparency(obj, 0)
						end
					else
						if flAttr or zoneAttr then
							setModelTransparency(obj, 0)
						end
					end
				end
			end
		end
	end
end

function CameraZoneController.Init()
	local susanAngle = 0

	RunService.RenderStepped:Connect(function(dt: number)
		scanTimer += dt
		if scanTimer >= 2.0 then
			scanTimer = 0
			scanAnimatedSubMeshes()
		end

		local localPlayer = Players.LocalPlayer
		local char = localPlayer and localPlayer.Character
		local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
		local cam = Workspace.CurrentCamera

		-- 1. Camera Zone Wall-Hide Rules (lightweight attribute check, zero raycasts; H4 respects active reveal floor!)
		if root and cam then
			local pIdx, fl, zName = detectPlayerPlotAndFloor(root.Position)
			activePlotIndex = pIdx
			activeZone = zName
			local revealFl = CameraDirectorController.GetRevealFloor()
			updateWallVisibility(pIdx, math.max(fl, revealFl or 1), zName, cam.CFrame.Position)
		end

		-- 2. Smooth Proximity Auto-Open Sliding Baojian Doors & Hinged Pavilion Double Doors
		if root then
			for inst, ds in pairs(doorStates) do
				if not inst.Parent then
					doorStates[inst] = nil
					continue
				end
				local doorPos = if inst:IsA("Model") then inst:GetPivot().Position else Vector3.zero
				local wantsOpen = (root.Position - doorPos).Magnitude <= DOOR_OPEN_DIST
				local target = if wantsOpen then 1 else 0
				ds.OpenAlpha += (target - ds.OpenAlpha) * math.min(1, dt * 8.0)

				if ds.Role == "SlidingDoor" then
					if ds.LeftPart and ds.LeftBase then
						ds.LeftPart.CFrame = ds.LeftBase * CFrame.new(-ds.OpenAlpha * 3.1, 0, 0)
					end
					if ds.RightPart and ds.RightBase then
						ds.RightPart.CFrame = ds.RightBase * CFrame.new(ds.OpenAlpha * 3.1, 0, 0)
					end
				elseif ds.Role == "PavDoor" then
					local swing = math.rad(ds.OpenAlpha * 82)
					if ds.LeftPart and ds.LeftBase then
						ds.LeftPart.CFrame = ds.LeftBase * CFrame.Angles(0, -swing, 0)
					end
					if ds.RightPart and ds.RightBase then
						ds.RightPart.CFrame = ds.RightBase * CFrame.Angles(0, swing, 0)
					end
				end
			end
		end

		-- 3. Spin LazySusan_Ring sub-meshes inside unlocked banquet tables
		susanAngle = (susanAngle + dt * LAZY_SUSAN_SPEED_RAD) % (math.pi * 2)
		for ring, baseCF in pairs(lazySusans) do
			if not ring.Parent then
				lazySusans[ring] = nil
			else
				ring.CFrame = baseCF * CFrame.Angles(0, susanAngle, 0)
			end
		end
	end)
end

return CameraZoneController
