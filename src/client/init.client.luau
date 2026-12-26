--!strict
-- Imperial Hot Pot Tycoon (v1.0) — Client Entry Point, Responsive UIScale & Pad Touch Detector

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local Workspace = game:GetService("Workspace")

local localPlayer = Players.LocalPlayer
local playerGui = localPlayer:WaitForChild("PlayerGui")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Remotes = require(Shared.Net.Remotes)

local Controllers = script:WaitForChild("Controllers")
local HUDController = require(Controllers.HUDController)
local ModalController = require(Controllers.ModalController)
local TutorialController = require(Controllers.TutorialController)
local VisualFleetController = require(Controllers.VisualFleetController)
local NPCAnimatorController = require(Controllers.NPCAnimatorController)
local TableVFXController = require(Controllers.TableVFXController)
local CustomerModeUI = require(Controllers.CustomerModeUI)
local CameraZoneController = require(Controllers.CameraZoneController)
local PlayerActivityController = require(Controllers.PlayerActivityController)
local DayNightController = require(Controllers.DayNightController)
local AudioController = require(Controllers.AudioController)
local CameraDirectorController = require(Controllers.CameraDirectorController)
local AdminPanelController = require(Controllers.AdminPanelController)

-- SoundGroups controlled live by More -> Music/SFX sliders (Medium Fix)
local function ensureSoundGroup(name: string, defaultVol: number): SoundGroup
	local existing = SoundService:FindFirstChild(name)
	if existing and existing:IsA("SoundGroup") then
		return existing
	end
	local sg = Instance.new("SoundGroup")
	sg.Name = name
	sg.Volume = defaultVol
	sg.Parent = SoundService
	return sg
end
local musicGroup = ensureSoundGroup("MusicGroup", 0.40)
local sfxGroup = ensureSoundGroup("SFXGroup", 0.80)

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
	-- Keep floor at 0.85 so all >= 62px buttons stay >= 52.7px (>= 52px mobile touch rule!)
	uiScale.Scale = math.clamp(minAxis / 720, 0.85, 1.15)
end
updateResponsiveScale()
if Workspace.CurrentCamera then
	Workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(updateResponsiveScale)
end

-- 2. Initialize all 13 Client Controllers (v2.2: CameraZone, CameraDirector, AdminPanel, PlayerActivity, DayNight & Audio)
ModalController.Init(rootGui)
HUDController.Init(rootGui, function(navId: string)
	ModalController.Toggle(navId)
end)
TutorialController.Init(rootGui)
VisualFleetController.Init()
NPCAnimatorController.Init()
TableVFXController.Init(rootGui)
CustomerModeUI.Init(rootGui)
CameraZoneController.Init()
CameraDirectorController.Init()
PlayerActivityController.Init(rootGui)
DayNightController.Init()
AudioController.Init(musicGroup, sfxGroup, rootGui)
AdminPanelController.Init(rootGui)

-- 3. Fetch Initial Snapshot (with startup-race retry) & Subscribe to Live Server Sync (High #3 Fix)
local myPlotIndex: number? = nil
local latestProfile: any = nil
local latestGuestsSeated: number? = nil
local latestGuestsCap: number? = nil

local function applyProfileUpdate(profile: any, guestsSeated: number?, guestsCap: number?)
	latestProfile = profile
	if guestsSeated ~= nil then
		latestGuestsSeated = guestsSeated
	end
	if guestsCap ~= nil then
		latestGuestsCap = guestsCap
	end
	HUDController.UpdateProfile(profile, latestGuestsSeated, latestGuestsCap)
	ModalController.UpdateProfile(profile)
	TutorialController.UpdateProfile(profile)
	CameraDirectorController.UpdateProfile(profile)
	PlayerActivityController.SetMyPlotIndex(myPlotIndex)
	PlayerActivityController.UpdateProfile(profile)
	AudioController.OnProfileUpdated(profile)
	if profile.Settings then
		local low = profile.Settings.LowFXMode == true
		VisualFleetController.SetLowFX(low)
		NPCAnimatorController.SetLowFX(low)
		TableVFXController.SetLowFX(low)
		CameraZoneController.SetLowFX(low)
		CameraDirectorController.SetLowFX(low)
		TutorialController.SetLowFX(low)
		DayNightController.SetLowFX(low)
		if type(profile.Settings.MusicVolume) == "number" then
			musicGroup.Volume = math.clamp(profile.Settings.MusicVolume, 0, 1)
		end
		if type(profile.Settings.SFXVolume) == "number" then
			sfxGroup.Volume = math.clamp(profile.Settings.SFXVolume, 0, 1)
		end
	end
	if myPlotIndex then
		NPCAnimatorController.SyncStaffVisuals(myPlotIndex, profile)
	end
end

-- Listen immediately to PlotAssigned & GuestCountsSync BEFORE invoking snapshot (prevents startup race!)
Remotes.GetEvent(Remotes.Events.PlotAssigned).OnClientEvent:Connect(function(plotIdx: any)
	if type(plotIdx) == "number" then
		myPlotIndex = plotIdx
		TableVFXController.SetMyPlotIndex(plotIdx)
		CameraZoneController.SetMyPlotIndex(plotIdx)
		CameraDirectorController.SetMyPlotIndex(plotIdx)
		TutorialController.SetMyPlotIndex(plotIdx)
		PlayerActivityController.SetMyPlotIndex(plotIdx)
		AudioController.SetMyPlotIndex(plotIdx)
		if latestProfile then
			NPCAnimatorController.SyncStaffVisuals(plotIdx, latestProfile)
		end
	end
end)

Remotes.GetEvent(Remotes.Events.GuestCountsSync).OnClientEvent:Connect(function(seated: any, cap: any)
	if type(seated) == "number" and type(cap) == "number" then
		latestGuestsSeated = seated
		latestGuestsCap = cap
		if latestProfile then
			HUDController.UpdateProfile(latestProfile, seated, cap)
		end
	end
end)

Remotes.GetEvent(Remotes.Events.ProfileSync).OnClientEvent:Connect(function(profile: any)
	applyProfileUpdate(profile)
end)

local function fetchSnapshotWithRetry()
	for attempt = 1, 6 do
		local ok, snap = pcall(function()
			return Remotes.GetFunction(Remotes.Functions.GetInitialSnapshot):InvokeServer()
		end)
		if ok and type(snap) == "table" then
			AdminPanelController.SetAuthorized(snap.IsAdmin == true)
			if snap.PlotIndex then
				myPlotIndex = snap.PlotIndex
				TableVFXController.SetMyPlotIndex(snap.PlotIndex)
				CameraZoneController.SetMyPlotIndex(snap.PlotIndex)
				CameraDirectorController.SetMyPlotIndex(snap.PlotIndex)
				TutorialController.SetMyPlotIndex(snap.PlotIndex)
				PlayerActivityController.SetMyPlotIndex(snap.PlotIndex)
				AudioController.SetMyPlotIndex(snap.PlotIndex)
			end
			if snap.Profile then
				applyProfileUpdate(snap.Profile, snap.GuestsSeated, snap.GuestsCap)
			end
			if snap.PendingOffline then
				HUDController.ShowOfflineModal(snap.PendingOffline)
			end
			if myPlotIndex ~= nil and latestProfile ~= nil then
				return
			end
		end
		task.wait(0.5 * attempt)
	end
end
task.spawn(fetchSnapshotWithRetry)

-- 4. Lightweight Proximity Pad Detector (Collect Cash, Rear Dock, [DINE HERE!], Green Pads, Gold Elevator, Sauce Bar)
local lastCheck = 0
local lastDinePrompt = 0
local lastElevatorFire = 0
local lastSauceFire = 0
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

	local now = os.clock()
	for _, plotFolder in ipairs(plotsFolder:GetChildren()) do
		local plotIdx = tonumber(string.match(plotFolder.Name, "%d+"))
		if not plotIdx then
			continue
		end

		-- [DINE HERE!] Customer Mode entry pad works on OTHER players' occupied plots
		if plotIdx ~= myPlotIndex then
			local dinePad = plotFolder:FindFirstChild("DineHerePad") :: BasePart?
			if dinePad and (root.Position - dinePad.Position).Magnitude <= 5.0 and (now - lastDinePrompt) > 4.0 then
				lastDinePrompt = now
				Remotes.GetEvent(Remotes.Events.RequestEnterCustomerMode):FireServer(plotIdx)
			end
		end

		-- Own plot Collect Cash, Rear Dock Pickup, Gold Lantern Express Elevator, DIY Sauce Bar & Active Green Pads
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

			-- B2 Fix: Gold Lantern Express Elevator proximity trigger across Floors 1 <-> 2 <-> 3
			local elevFolder = plotFolder:FindFirstChild("ElevatorPads")
			if elevFolder and (now - lastElevatorFire) >= 1.25 then
				for _, elevInst in ipairs(elevFolder:GetChildren()) do
					if elevInst:IsA("BasePart") and (root.Position - elevInst.Position).Magnitude <= 5.0 then
						lastElevatorFire = now
						Remotes.GetEvent(Remotes.Events.RequestUseElevator):FireServer()
						break
					end
				end
			end

			-- Interactive DIY Sauce Bar proximity trigger (when unlocked)
			local unlocksFolder = plotFolder:FindFirstChild("UnlockedAssets")
			if unlocksFolder and (now - lastSauceFire) >= 15.5 then
				local sauceInst = unlocksFolder:FindFirstChild("z1b_diy_sauce_bar")
				if sauceInst then
					local saucePos = if sauceInst:IsA("BasePart") then sauceInst.Position elseif sauceInst:IsA("Model") then sauceInst:GetPivot().Position else nil
					if saucePos and (root.Position - saucePos).Magnitude <= 7.0 then
						lastSauceFire = now
						Remotes.GetEvent(Remotes.Events.RequestMixSauceBar):FireServer()
					end
				end
			end

			local greenFolder = plotFolder:FindFirstChild("GreenPads")
			if greenFolder then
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
