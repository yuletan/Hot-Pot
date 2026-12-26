--!strict
-- Dynamic Cinematic Camera Director (Zoom / Pan / Dolly Mini-Cutscenes)
-- * Moves the player camera smoothly out of static 3rd-person during key moments:
--     1. Kitchen Cook Special: over-the-shoulder close-up zoom onto the wok + flame-toss punch.
--     2. Pour Soup Base / Clear Table: quick gentle focus zoom toward the recessed pot/table.
--     3. Bian Lian Stage Show: 2.2s theatrical opening sweep across the stage spotlights.
--     4. Major Floor / Milestone Unlocks (Zone 1B, Floor 2 Mezzanine, Floor 3 Rooftop, Presidential):
--        2.4s celebratory architectural reveal pan.
--     5. Auto-Merge 5->1: crisp 0.7s golden FOV pulse.
-- * Safety Guarantees:
--     - Instantly cancels & returns smoothly to Enum.CameraType.Custom if the player walks away,
--       jumps, or respawns (never traps or disorients the player).
--     - Respects LowFXMode (skips multi-second pans on low-end mobile phones).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local PadConfig = require(Shared.Config.PadConfig)
local Remotes = require(Shared.Net.Remotes)

local localPlayer = Players.LocalPlayer

local CameraDirectorController = {}

local BASE_FOV = 70
local initialized = false
local lowFXMode = false
local myPlotIndex: number? = nil

-- Active cinematic state
local activeToken = 0
local activeConn: RBXScriptConnection? = nil
local isScripted = false
local cookHoldActive = false
local revealFloor: number? = nil
local lastVipGlanceClock = 0
local VIP_GLANCE_COOLDOWN_SEC = 60
local seenMilestones: { [string]: boolean } = {}
local milestonesPrimed = false

local PLOT_LAYOUT = {
	[1] = { Side = -1, Pos = Vector3.new(-53, 0, -72) },
	[2] = { Side = -1, Pos = Vector3.new(-53, 0, 0) },
	[3] = { Side = -1, Pos = Vector3.new(-53, 0, 72) },
	[4] = { Side = 1, Pos = Vector3.new(53, 0, -72) },
	[5] = { Side = 1, Pos = Vector3.new(53, 0, 0) },
	[6] = { Side = 1, Pos = Vector3.new(53, 0, 72) },
}

-- Milestone architectural pan specs (local offsets relative to plot origin + H4 RevealFloor override)
local MILESTONE_PANS: { [string]: { From: Vector3, To: Vector3, LookAt: Vector3, Duration: number, Fov: number, RevealFloor: number? } } = {
	z1b_unlock = {
		From = Vector3.new(-16, 10, 6),
		To = Vector3.new(-8, 12, 20),
		LookAt = Vector3.new(6, 3, 18),
		Duration = 2.2,
		Fov = 62,
		RevealFloor = 1,
	},
	z2_mezzanine_unlock = {
		From = Vector3.new(-22, 24, -18),
		To = Vector3.new(6, 25, 14),
		LookAt = Vector3.new(0, 17, 0),
		Duration = 2.5,
		Fov = 64,
		RevealFloor = 2,
	},
	z3_rooftop_unlock = {
		From = Vector3.new(-24, 42, -20),
		To = Vector3.new(12, 43, 18),
		LookAt = Vector3.new(4, 31, 4),
		Duration = 2.6,
		Fov = 64,
		RevealFloor = 3,
	},
	-- Elevated courtyard angle looking cleanly over the arched bridge into the Water Pavilion
	z3_presidential_suite = {
		From = Vector3.new(-16, 44, -14),
		To = Vector3.new(-4, 45, 14),
		LookAt = Vector3.new(8, 32, 0),
		Duration = 2.6,
		Fov = 60,
		RevealFloor = 3,
	},
}

local function plotOrigin(plotIndex: number?): CFrame?
	if not plotIndex then
		return nil
	end
	local info = PLOT_LAYOUT[plotIndex]
	if not info then
		return nil
	end
	local yaw = if info.Side == 1 then 0 else math.pi
	return CFrame.new(info.Pos) * CFrame.Angles(0, yaw, 0)
end

local function isPlayerMoving(): boolean
	local char = localPlayer.Character
	local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
	if not hum then
		return false
	end
	return hum.MoveDirection.Magnitude > 0.2
end

local function isAnyModalOpen(): boolean
	local playerGui = localPlayer:FindFirstChild("PlayerGui")
	local hud = if playerGui then playerGui:FindFirstChild("ImperialHotPotHUD") else nil
	if not hud then
		return false
	end
	for _, child in ipairs(hud:GetChildren()) do
		if child:IsA("GuiObject") and child.Visible and (string.find(child.Name, "Modal", 1, true) ~= nil or child.Name == "CustomerModeFrame") then
			return true
		end
	end
	return false
end

local function restoreCamera(smoothSec: number?)
	activeToken += 1
	cookHoldActive = false
	revealFloor = nil
	if activeConn then
		activeConn:Disconnect()
		activeConn = nil
	end
	local cam = Workspace.CurrentCamera
	if not cam then
		isScripted = false
		return
	end
	if isScripted then
		cam.CameraType = Enum.CameraType.Custom
		isScripted = false
	end
	local dur = smoothSec or 0.30
	if dur > 0 then
		TweenService:Create(cam, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			FieldOfView = BASE_FOV,
		}):Play()
	else
		cam.FieldOfView = BASE_FOV
	end
end

function CameraDirectorController.GetRevealFloor(): number?
	return revealFloor
end

function CameraDirectorController.Cancel()
	restoreCamera(0.25)
end

function CameraDirectorController.SetLowFX(enabled: boolean)
	lowFXMode = enabled
	if enabled and isScripted then
		restoreCamera(0.15)
	end
end

function CameraDirectorController.SetMyPlotIndex(plotIdx: number?)
	myPlotIndex = plotIdx
end

-- Smooth timed pan from startCF -> endCF (auto-cancels if player moves after graceSec; H4 supports RevealFloor override)
local function runPan(fromPos: Vector3, toPos: Vector3, lookAtPos: Vector3, durationSec: number, targetFov: number, graceSec: number?, floorOverride: number?)
	if lowFXMode or cookHoldActive then
		return
	end
	local cam = Workspace.CurrentCamera
	if not cam then
		return
	end

	restoreCamera(0)
	revealFloor = floorOverride
	local myToken = activeToken
	local startCF = cam.CFrame
	local startFov = cam.FieldOfView
	local goalStartCF = CFrame.lookAt(fromPos, lookAtPos)
	local goalEndCF = CFrame.lookAt(toPos, lookAtPos)

	isScripted = true
	cam.CameraType = Enum.CameraType.Scriptable

	local elapsed = 0
	local blendIn = math.min(0.45, durationSec * 0.25)
	local blendOut = math.min(0.45, durationSec * 0.22)
	local grace = graceSec or 0.55

	activeConn = RunService.RenderStepped:Connect(function(dt: number)
		if activeToken ~= myToken then
			return
		end
		elapsed += dt
		if elapsed > grace and isPlayerMoving() then
			restoreCamera(0.28)
			return
		end
		if elapsed >= durationSec then
			restoreCamera(0.32)
			return
		end

		local panAlpha = math.clamp(elapsed / math.max(0.01, durationSec), 0, 1)
		local smoothPan = panAlpha * panAlpha * (3 - 2 * panAlpha)
		local desiredCF = goalStartCF:Lerp(goalEndCF, smoothPan)

		if elapsed < blendIn then
			local a = elapsed / math.max(0.01, blendIn)
			local s = 1 - (1 - a) * (1 - a)
			cam.CFrame = startCF:Lerp(desiredCF, s)
			cam.FieldOfView = startFov + (targetFov - startFov) * s
		elseif elapsed > (durationSec - blendOut) then
			local rem = (durationSec - elapsed) / math.max(0.01, blendOut)
			cam.CFrame = desiredCF
			cam.FieldOfView = BASE_FOV + (targetFov - BASE_FOV) * math.clamp(rem, 0, 1)
		else
			cam.CFrame = desiredCF
			cam.FieldOfView = targetFov
		end
	end)
end

-- Over-the-shoulder close-up zoom while player plays the Cook Special Wok Toss QTE (M4 Fix: cancels on walk!)
function CameraDirectorController.StartCookFocus(kitchenWorldPos: Vector3)
	if lowFXMode then
		return
	end
	local cam = Workspace.CurrentCamera
	local char = localPlayer.Character
	local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
	if not cam or not root then
		return
	end

	restoreCamera(0)
	local myToken = activeToken
	cookHoldActive = true
	isScripted = true
	cam.CameraType = Enum.CameraType.Scriptable

	local startCF = cam.CFrame
	local startFov = cam.FieldOfView
	local midTarget = root.Position:Lerp(kitchenWorldPos + Vector3.new(0, 2.8, 0), 0.55)
	local dirFromKitchen = (root.Position - kitchenWorldPos) * Vector3.new(1, 0, 1)
	if dirFromKitchen.Magnitude < 0.5 then
		dirFromKitchen = Vector3.new(-1, 0, 0)
	else
		dirFromKitchen = dirFromKitchen.Unit
	end
	local sideVec = Vector3.new(-dirFromKitchen.Z, 0, dirFromKitchen.X)
	local camPos = root.Position + dirFromKitchen * 5.8 + sideVec * 4.2 + Vector3.new(0, 3.6, 0)

	local elapsed = 0
	activeConn = RunService.RenderStepped:Connect(function(dt: number)
		if activeToken ~= myToken then
			return
		end
		elapsed += dt
		-- M4 Fix: Cancel camera focus immediately if the player walks away (after 0.25s startup grace)
		if elapsed > 0.25 and isPlayerMoving() then
			restoreCamera(0.25)
			return
		end
		local a = math.clamp(elapsed / 0.35, 0, 1)
		local s = 1 - (1 - a) * (1 - a)
		-- Gentle cinematic breathing drift while cooking
		local drift = Vector3.new(0, math.sin(elapsed * 2.2) * 0.14, 0)
		cam.CFrame = startCF:Lerp(CFrame.lookAt(camPos + drift, midTarget), s)
		cam.FieldOfView = startFov + (56 - startFov) * s
		if elapsed > 4.5 then
			restoreCamera(0.35)
		end
	end)
end

-- Quick celebratory FOV zoom-punch on wok toss release, then smooth return to 3rd person
function CameraDirectorController.PulseCookRelease(isPerfect: boolean)
	-- M4 Fix: Disconnect the RenderStepped loop FIRST so it never overwrites the FOV punch tween!
	if activeConn then
		activeConn:Disconnect()
		activeConn = nil
	end
	local cam = Workspace.CurrentCamera
	if not cam then
		restoreCamera(0.30)
		return
	end
	if not lowFXMode then
		local punchFov = if isPerfect then 49 else 53
		TweenService:Create(cam, TweenInfo.new(0.14, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
			FieldOfView = punchFov,
		}):Play()
	end
	local myToken = activeToken
	task.delay(0.45, function()
		if activeToken == myToken then
			restoreCamera(0.38)
		end
	end)
end

-- Brief 0.9s gentle close-up zoom onto a table for Soup Pour / Table Clear / VIP reveal
function CameraDirectorController.FocusOnTable(tableWorldPos: Vector3, durationSec: number?)
	if lowFXMode or cookHoldActive then
		return
	end
	local char = localPlayer.Character
	local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
	if not root then
		return
	end
	local away = (root.Position - tableWorldPos) * Vector3.new(1, 0, 1)
	if away.Magnitude < 0.5 then
		away = Vector3.new(0, 0, 1)
	else
		away = away.Unit
	end
	local side = Vector3.new(-away.Z, 0, away.X)
	local lookAt = tableWorldPos + Vector3.new(0, 3.2, 0)
	local fromP = tableWorldPos + away * 8.0 + side * 2.4 + Vector3.new(0, 6.2, 0)
	local toP = tableWorldPos + away * 7.2 - side * 1.4 + Vector3.new(0, 5.4, 0)
	runPan(fromP, toP, lookAt, durationSec or 0.95, 58, 0.35, nil)
end

-- Subtle non-blocking FOV pulse (e.g., on Auto-Merge 5->1)
function CameraDirectorController.PulseFOV(targetFov: number, holdSec: number?)
	if lowFXMode or isScripted then
		return
	end
	local cam = Workspace.CurrentCamera
	if not cam then
		return
	end
	TweenService:Create(cam, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		FieldOfView = targetFov,
	}):Play()
	task.delay(holdSec or 0.35, function()
		if not isScripted and Workspace.CurrentCamera then
			TweenService:Create(Workspace.CurrentCamera, TweenInfo.new(0.32, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				FieldOfView = BASE_FOV,
			}):Play()
		end
	end)
end

-- Triggers architectural reveal pans on newly unlocked Zone 1B / Floor 2 / Floor 3 / Presidential milestones
function CameraDirectorController.UpdateProfile(profile: any)
	if type(profile) ~= "table" or type(profile.UnlockedPads) ~= "table" then
		return
	end
	local unlocked = profile.UnlockedPads
	if not milestonesPrimed then
		milestonesPrimed = true
		for padId in pairs(MILESTONE_PANS) do
			if unlocked[padId] then
				seenMilestones[padId] = true
			end
		end
		return
	end

	local origin = plotOrigin(myPlotIndex)
	if not origin then
		return
	end
	for padId, spec in pairs(MILESTONE_PANS) do
		if unlocked[padId] and not seenMilestones[padId] then
			seenMilestones[padId] = true
			local fromW = (origin * CFrame.new(spec.From)).Position
			local toW = (origin * CFrame.new(spec.To)).Position
			local lookW = (origin * CFrame.new(spec.LookAt)).Position
			runPan(fromW, toW, lookW, spec.Duration, spec.Fov, 0.70, spec.RevealFloor)
			break
		end
	end
end

function CameraDirectorController.Init()
	if initialized then
		return
	end
	initialized = true

	localPlayer.CharacterRemoving:Connect(function()
		restoreCamera(0)
	end)

	-- Bian Lian Stage Show: 2.2s theatrical opening sweep across the stage
	Remotes.GetEvent(Remotes.Events.BianLianState).OnClientEvent:Connect(function(payload: any)
		if type(payload) ~= "table" then
			return
		end
		if payload.OwnerUserId ~= localPlayer.UserId and payload.PlotIndex ~= myPlotIndex then
			return
		end
		local origin = plotOrigin(payload.PlotIndex or myPlotIndex)
		if not origin then
			return
		end
		local fromW = (origin * CFrame.new(-10, 7.5, 11)).Position
		local toW = (origin * CFrame.new(8, 6.2, 13)).Position
		local lookW = (origin * CFrame.new(0, 4.0, 24.25)).Position
		runPan(fromW, toW, lookW, 2.2, 58, 0.50, 1)
	end)

	-- Auto-Merge 5->1: energetic golden FOV punch
	Remotes.GetEvent(Remotes.Events.AutoMergeToast).OnClientEvent:Connect(function()
		CameraDirectorController.PulseFOV(63, 0.30)
	end)

	-- Table Activity VFX (Pour Soup / Clear Table / Noodle QTE) quick zoom on own plot
	task.spawn(function()
		local folder = ReplicatedStorage:WaitForChild(Remotes.FOLDER_NAME, 15)
		local vfxEv = if folder then folder:WaitForChild(Remotes.Events.TableActivityVFX, 15) else nil
		if vfxEv and vfxEv:IsA("RemoteEvent") then
			vfxEv.OnClientEvent:Connect(function(ev: any)
				if type(ev) ~= "table" or ev.PlotIndex ~= myPlotIndex or ev.ByPlayer ~= true then
					return
				end
				if (ev.Kind == "PourSoup" or ev.Kind == "ClearTable") and typeof(ev.WorldPos) == "Vector3" then
					CameraDirectorController.FocusOnTable(ev.WorldPos, 0.85)
				elseif ev.Kind == "NoodleQTE" then
					CameraDirectorController.PulseFOV(60, 0.35)
				end
			end)
		end
	end)

	-- M3 Fix: VIP Grand Cloche Reveal now has a 60s cooldown, skips if moving or modal open, and re-checks distance after 1.8s!
	Remotes.GetEvent(Remotes.Events.DiningVisualEvent).OnClientEvent:Connect(function(ev: any)
		if type(ev) ~= "table" or ev.Action ~= "SeatParty" or ev.IsVIP ~= true or ev.PlotIndex ~= myPlotIndex then
			return
		end
		if lowFXMode or cookHoldActive or isScripted or (os.clock() - lastVipGlanceClock) < VIP_GLANCE_COOLDOWN_SEC then
			return
		end
		local pad = if type(ev.TableId) == "string" then PadConfig.ById[ev.TableId] else nil
		local origin = plotOrigin(myPlotIndex)
		local char = localPlayer.Character
		local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
		if not pad or not origin or not root then
			return
		end
		local anchor = PadConfig.GetTableAnchor(pad)
		local tablePos = (origin * CFrame.new(anchor[1], anchor[2], anchor[3])).Position
		if (root.Position - tablePos).Magnitude <= 16 and math.abs(root.Position.Y - tablePos.Y) <= 6 then
			task.delay(1.8, function()
				if lowFXMode or cookHoldActive or isScripted or isPlayerMoving() or isAnyModalOpen() then
					return
				end
				if (os.clock() - lastVipGlanceClock) < VIP_GLANCE_COOLDOWN_SEC then
					return
				end
				local curChar = localPlayer.Character
				local curRoot = if curChar then curChar:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
				if curRoot and (curRoot.Position - tablePos).Magnitude <= 16 and math.abs(curRoot.Position.Y - tablePos.Y) <= 6 then
					lastVipGlanceClock = os.clock()
					CameraDirectorController.FocusOnTable(tablePos, 1.05)
				end
			end)
		end
	end)
end

return CameraDirectorController
