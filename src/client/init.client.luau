--!strict
-- Imperial Hot Pot Tycoon (v1.0) — Client Entry Point, Responsive UIScale & Pad Touch Detector

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local localPlayer = Players.LocalPlayer
local playerGui = localPlayer:WaitForChild("PlayerGui")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local PadConfig = require(Shared.Config.PadConfig)
local Remotes = require(Shared.Net.Remotes)

local Controllers = script:WaitForChild("Controllers")
local HUDController = require(Controllers.HUDController)
local ModalController = require(Controllers.ModalController)
local TutorialController = require(Controllers.TutorialController)
local VisualFleetController = require(Controllers.VisualFleetController)
local NPCAnimatorController = require(Controllers.NPCAnimatorController)
local TableVFXController = require(Controllers.TableVFXController)
local CustomerModeUI = require(Controllers.CustomerModeUI)

-- 1. Create single cross-play ScreenGui with CoreUISafeInsets + Responsive UIScale (TRAP 10)
local rootGui = Instance.new("ScreenGui")
rootGui.Name = "ImperialHotPotHUD"
rootGui.ResetOnSpawn = false
rootGui.IgnoreGuiInset = false
rootGui.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
rootGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
rootGui.Parent = playerGui

local uiScale = Instance.new("UIScale")
uiScale.Scale = 1.0
uiScale.Parent = rootGui

local function updateResponsiveScale()
	local cam = Workspace.CurrentCamera
	if not cam then
		return
	end
	local minAxis = math.min(cam.ViewportSize.X, cam.ViewportSize.Y)
	-- Scale cleanly down on small landscape phones while keeping touch targets >= 52px
	uiScale.Scale = math.clamp(minAxis / 720, 0.78, 1.15)
end
updateResponsiveScale()
if Workspace.CurrentCamera then
	Workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(updateResponsiveScale)
end

-- 2. Initialize all 7 Client Controllers
ModalController.Init(rootGui)
HUDController.Init(rootGui, function(navId: string)
	ModalController.Toggle(navId)
end)
TutorialController.Init(rootGui)
VisualFleetController.Init()
NPCAnimatorController.Init()
TableVFXController.Init(rootGui)
CustomerModeUI.Init(rootGui)

-- 3. Fetch Initial Snapshot & Subscribe to Live Server Profile Updates
local myPlotIndex: number? = nil
local latestProfile: any = nil

local function applyProfileUpdate(profile: any, guestsSeated: number?, guestsCap: number?)
	latestProfile = profile
	HUDController.UpdateProfile(profile, guestsSeated, guestsCap)
	ModalController.UpdateProfile(profile)
	TutorialController.UpdateProfile(profile)
	if profile.Settings then
		local low = profile.Settings.LowFXMode == true
		VisualFleetController.SetLowFX(low)
		NPCAnimatorController.SetLowFX(low)
		TableVFXController.SetLowFX(low)
	end
end

local ok, snap = pcall(function()
	return Remotes.GetFunction(Remotes.Functions.GetInitialSnapshot):InvokeServer()
end)
if ok and type(snap) == "table" then
	myPlotIndex = snap.PlotIndex
	if snap.Profile then
		applyProfileUpdate(snap.Profile, snap.GuestsSeated, snap.GuestsCap)
	end
	if snap.PendingOffline then
		HUDController.ShowOfflineModal(snap.PendingOffline)
	end
end

Remotes.GetEvent(Remotes.Events.ProfileSync).OnClientEvent:Connect(function(profile: any)
	applyProfileUpdate(profile)
end)

-- 4. Lightweight Proximity Pad Detector (Collect Cash, Rear Dock Pickup, [DINE HERE!], Green Tycoon Pads)
local lastCheck = 0
local lastDinePrompt = 0
local lastGreenPadFire: { [string]: number } = {}

RunService.Heartbeat:Connect(function(dt: number)
	lastCheck += dt
	if lastCheck < 0.30 then
		return
	end
	lastCheck = 0

	local char = localPlayer.Character
	local root = if char then char:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
	if not root then
		return
	end

	local plotsFolder = Workspace:FindFirstChild("TycoonPlots")
	if not plotsFolder then
		return
	end

	for _, plotFolder in ipairs(plotsFolder:GetChildren()) do
		local plotIdx = tonumber(string.match(plotFolder.Name, "%d+"))
		if not plotIdx then
			continue
		end

		-- [DINE HERE!] Customer Mode entry pad works on ANY occupied plot
		local dinePad = plotFolder:FindFirstChild("DineHerePad") :: BasePart?
		if dinePad and (root.Position - dinePad.Position).Magnitude <= 5.0 and (os.clock() - lastDinePrompt) > 4.0 then
			lastDinePrompt = os.clock()
			Remotes.GetEvent(Remotes.Events.RequestEnterCustomerMode):FireServer(plotIdx)
		end

		-- Own plot Collect Cash, Rear Dock Pickup & Active Green Tycoon Pads
		if plotIdx == myPlotIndex then
			local cashPad = plotFolder:FindFirstChild("CollectCashPad") :: BasePart?
			if cashPad and (root.Position - cashPad.Position).Magnitude <= 6.0 then
				Remotes.GetEvent(Remotes.Events.RequestCollectCash):FireServer()
			end
			local dockPad = plotFolder:FindFirstChild("RearDockPickupPad") :: BasePart?
			if dockPad and (root.Position - dockPad.Position).Magnitude <= 7.5 then
				Remotes.GetEvent(Remotes.Events.RequestManualSupplyPickup):FireServer()
				Remotes.GetEvent(Remotes.Events.RequestGoldenParcelPickup):FireServer()
			end

			local greenFolder = plotFolder:FindFirstChild("GreenPads")
			if greenFolder then
				local now = os.clock()
				for _, padInst in ipairs(greenFolder:GetChildren()) do
					if padInst:IsA("BasePart") then
						local dist = (root.Position - padInst.Position).Magnitude
						if dist <= 5.2 and (now - (lastGreenPadFire[padInst.Name] or 0)) >= 0.65 then
							local padCost = (padInst:GetAttribute("PadCost") :: number?) or 0
							local cash = if latestProfile then (latestProfile.Cash or 0) else 0
							if cash >= padCost then
								lastGreenPadFire[padInst.Name] = now
								Remotes.GetEvent(Remotes.Events.RequestStepPad):FireServer(padInst.Name)
							end
						end
					end
				end
			end
		end
	end
end)

print("[ImperialHotPotTycoon] Client v1.0 initialized (Minimalist Cross-Play HUD + Responsive UIScale).")
